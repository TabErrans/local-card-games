"""Bounded, append-only human game history. Full means stop saving, never prune."""
import time, uuid
from engine import serialization as json
from pathlib import Path
from engine.file_lock import exclusive
from .network import BASE
from .learning import write_json
ROOT=BASE/'data'
CONFIG=ROOT/'history-settings.json'
CAPACITIES={"low":10,"medium":100,"high":500}
DEFAULT_MIB=CAPACITIES["medium"]

def files():return sorted(ROOT.glob('**/matches/*.json'))+sorted(ROOT.glob('**/partidas/*.json'))
def status():
    paths=files();used=sum(p.stat().st_size for p in paths)
    limit=json.loads(CONFIG.read_text()).get('limit_mib',DEFAULT_MIB) if CONFIG.exists() else DEFAULT_MIB
    return dict(capacity=next((k for k,v in CAPACITIES.items() if v==limit),"custom"),capacities=CAPACITIES,limit_mib=limit,used_bytes=used,matches=len(paths),full=used>=limit*1024*1024,path=str(ROOT))
def configure(limit):
    if isinstance(limit,str):
        if limit not in CAPACITIES:raise ValueError("Capacity must be low, medium or high")
        limit=CAPACITIES[limit]
    if isinstance(limit,bool) or int(limit)!=limit or not 1<=limit<=10000:raise ValueError('History limit must be 1..10000 MiB')
    with exclusive(ROOT/'history.lock'):write_json(CONFIG,dict(limit_mib=int(limit)))
    return status()
def save(record,destination):
    payload=json.dumps(record,ensure_ascii=False,indent=2).encode()
    with exclusive(ROOT/'history.lock'):
        target=destination/f"partida-{record['seed']}.json"
        if target.exists():return dict(saved=True,new=False,**status())
        current=status()
        if current['used_bytes']+len(payload)>current['limit_mib']*1024*1024:
            return dict(saved=False,new=False,**current,reason='history_full')
        destination.mkdir(parents=True,exist_ok=True)
        # Atomic publication prevents learning from seeing a partial match.
        temp=target.with_suffix('.'+uuid.uuid4().hex+'.tmp')
        temp.write_bytes(payload);temp.replace(target)
        return dict(saved=True,new=True,**status())

def enrich(record,game_class):
    game=game_class(record['seed'],record.get('deck','french'))
    initial=dict(hands=game.hands,face_up=game.face_up,face_down=game.face_down)
    initial=json.loads(json.dumps(initial))
    actions=[]
    for index,a in enumerate(record['moves']):
        actions.append(dict(index=index,player=0 if a['kind']=='blocked' else game.turn,phase=game.phase(game.turn),action=a))
        game.play(a)
    return dict(record,history_schema=1,created_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
                initial=initial,actions=actions,completed=game.finished,training_eligible=game.finished,
                automatic_discards=getattr(game,'discards',[]),automatic_pickups=getattr(game,'automatic_pickups',[]))
