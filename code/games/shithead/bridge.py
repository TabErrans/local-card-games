"""Local Godot process. No network communications."""
import base64
from engine import serialization as json
import os
from pathlib import Path
import subprocess
import sys
import uuid
from functools import partial
from .rules import Game,card_info,RULES
from .rules_v1 import Game as GameV1
from .rules_v2 import Game as GameV2
from .rules_v7 import Game as GameV7
from .rules_v6 import Game as GameV6
from .rules_v5 import Game as GameV5
from .network_v5 import Network as NetworkV5
from .rules_v4 import Game as GameV4
from .network_v4 import Network as NetworkV4
from .rules_v3 import Game as GameV3
from .network_v3 import Network as NetworkV3
from .network_v2 import Network as PreviousNetwork
from .network_inventory import Network as InventoryNetwork
from .network import Network,BASE,load_policy
from .inspection import play_and_explain
from .learning import model_in_scope,active,state,model_path,DATA,MATCHES,STATE,write_json

ROOT=BASE.parents[1]


FIXED_MODELS = {'easy': 'initial', 'medium': 'estratega_v1', 'hard': 'maestro_v1'}
DIFFICULTIES = {*FIXED_MODELS, 'adaptive'}


def prepare_model(seed,difficulty="adaptive"):
    if difficulty not in DIFFICULTIES:raise ValueError("Unknown difficulty")
    folder=DATA/'sessions';folder.mkdir(parents=True,exist_ok=True)
    path=folder/f'{seed}.json'
    try:
        with path.open('x') as f:json.dump(dict(model=active()['model'] if difficulty=='adaptive' else FIXED_MODELS[difficulty],difficulty=difficulty),f)
    except FileExistsError:pass
    return json.loads(path.read_text())['model']


def start_learning():
    if os.environ.get('CARDS_ANDROID')=='1':
        from engine.mobile_tasks import submit
        from .learning import learn
        submit('learning',learn)
        return
    if state().get('state')!='training':
        write_json(STATE,dict(state='pending',message='Match saved. Preparing local learning…'))
    logs=DATA/'logs';logs.mkdir(parents=True,exist_ok=True)
    with (logs/(uuid.uuid4().hex+'.log')).open('x') as log:
        environment=os.environ.copy();environment['OPENBLAS_NUM_THREADS']='1'
        subprocess.Popen([sys.executable,'-m','games.shithead.learning'],cwd=ROOT,
                         stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,
                         env=environment,start_new_session=True)


def normalize(a):
    r=dict(a)
    for field in ('cards','face_up'):
        if field in r:r[field]=sorted(int(c) for c in r[field])
    for k in ('index','card'):
        if k in r:r[k]=int(r[k])
    return r


def process(request,save=True):
    if request.get('action') in ('player_stats', 'history_export'):
        from .transfer import stats, export_history
        return stats() if request['action']=='player_stats' else export_history()
    rules=request.get('rules',RULES)
    if rules not in (RULES,'automatic-pickup-v7','base-v1','seven-eight-v2','initial-swap-v3','transparent-start-v4','four-in-hand-v5','seven-inclusive-v6'):raise ValueError('Unknown rules version')
    if request.get('action')=='ranking':return json.loads((BASE/'models'/'model_ranking.json').read_text())
    if request.get('action')=='learning':return state()
    if request.get('action') in ('history','history_limit'):
        from .history import status,configure
        return configure(request.get('capacity',request.get('limit_mib'))) if request['action']=='history_limit' else status()
    if request.get('action') in ('compare_start','compare_status'):
        from .comparison import start,status
        return start() if request['action']=='compare_start' else status()
    seed=int(request['seed']);moves=[normalize(a) for a in request.get('moves',[])]
    kind=request.get('deck','french')
    variant=request.get('variant','classic')
    three_mode=request.get('three_mode','transparent')
    game_type={'automatic-pickup-v7':partial(GameV7,variant=variant,three_mode=three_mode),RULES:partial(Game,variant=variant,three_mode=three_mode),'seven-inclusive-v6':partial(GameV6,variant=variant),'four-in-hand-v5':partial(GameV5,variant=variant),'transparent-start-v4':GameV4,'base-v1':GameV1,'seven-eight-v2':GameV2,'initial-swap-v3':GameV3}[rules]
    p=game_type(seed,kind)
    pile_event=None
    for i,a in enumerate(moves):
        if i==len(moves)-1 and rules==RULES:
            pile_event=play_and_explain(p,a)
        else:
            p.play(a)
    difficulty=request.get('difficulty','adaptive')
    if difficulty not in DIFFICULTIES:raise ValueError('Unknown difficulty')
    default_model=active()['model'] if difficulty=='adaptive' and not save else FIXED_MODELS.get(difficulty,'initial')
    name=prepare_model(seed,difficulty) if save and rules==RULES else request.get('model',default_model)
    if save and rules==RULES:
        session=json.loads((DATA/'sessions'/f'{seed}.json').read_text())
        # Saved Hard games from earlier versions stay pinned to Estratega.
        difficulty=session.get('difficulty','adaptive')
        if difficulty!='adaptive' or 'difficulty' not in session:
            difficulty=next((key for key,value in FIXED_MODELS.items() if value==name),difficulty)
    model_file=model_path(name)
    if rules!=RULES:
        data_root=BASE/'data' if rules=='base-v1' else BASE/'data'/rules
        session=data_root/'sessions'/f'{seed}.json'
        name=json.loads(session.read_text())['model'] if session.exists() else 'initial'
        if name=='initial':
            model_file=BASE/'modelo_mixto.npz' if rules=='base-v1' else BASE/'models'/('initial_v2.npz' if rules=='seven-eight-v2' else 'initial_v3.npz' if rules=='initial-swap-v3' else 'initial_v4.npz' if rules=='transparent-start-v4' else 'initial_v5.npz' if rules=='four-in-hand-v5' else 'initial_v6.npz')
        else:
            model_file=(BASE/'models' if rules=='base-v1' else BASE/'models'/rules)/name
    action=request.get('action','state')
    revelation=None
    def apply_action(action):
        nonlocal revelation,pile_event
        if action.get('kind')=='blind':
            if action not in p.legal_actions():raise ValueError('Invalid move for this turn')
            card=p.face_down[p.turn][action['index']]
            revelation=dict(player=p.turn,index=action['index'],card=card_info(card),
                            collects=not p.beats_pile(card),pile=[card_info(c) for c in p.pile]+[card_info(card)])
        if rules==RULES:
            pile_event=play_and_explain(p,action)
        else:
            p.play(action)
        moves.append(action)
    if action=='developer':
        from .inspection import inspect_game
        policy=(load_policy if rules in (RULES,"automatic-pickup-v7","seven-inclusive-v6") else NetworkV5 if rules=="four-in-hand-v5" else NetworkV4 if rules=="transparent-start-v4" else NetworkV3 if rules=="initial-swap-v3" else PreviousNetwork)(model_file)
        return inspect_game(game_type,seed,kind,moves,policy,name,rules)
    if action=='play':
        if p.turn!=0:raise ValueError("It is the neural player's turn")
        a=normalize(request['move']);apply_action(a)
    elif action=='blocked':
        if rules!=RULES:raise ValueError('This version does not support claiming a blocked game')
        a=dict(kind='blocked');p.play(a);moves.append(a)
    elif action=='agent':
        if p.turn!=1:raise ValueError('It is your turn')
        a=(load_policy if rules in (RULES,"automatic-pickup-v7","seven-inclusive-v6") else NetworkV5 if rules=="four-in-hand-v5" else NetworkV4 if rules=="transparent-start-v4" else NetworkV3 if rules=="initial-swap-v3" else PreviousNetwork)(model_file).choose(p.observe(1));apply_action(a)
    elif action!='state':raise ValueError('Unknown action')
    history_result=None
    if p.finished and save:
        destination=MATCHES if rules==RULES else (BASE/'data' if rules=='base-v1' else BASE/'data'/rules)/'matches'
        destination.mkdir(parents=True,exist_ok=True)
        record=dict(game_name='shithead',rules=rules,deck=kind,variant=variant,three_mode=three_mode,seed=seed,moves=moves,
                      winner=p.winner,result='blocked' if getattr(p,'blocked',False) else 'win',model=name,difficulty=difficulty)
        from .history import save,enrich
        history_result=save(enrich(record,game_type),destination)
        if history_result['new'] and rules==RULES and difficulty=='adaptive' and model_in_scope(name,'maestro_v1'):start_learning()
    v=p.observe(0)
    if difficulty=='adaptive':
        opponent='Adaptive · Maestro' if model_in_scope(name,'maestro_v1') else 'Adaptive'
    else:
        opponent={'initial':'Base','estratega_v1':'Estratega','maestro_v1':'Maestro'}.get(name,'Adaptive')
    return dict(difficulty=difficulty,opponent_name=opponent,history=history_result,variant=variant,three_mode=three_mode,discards=getattr(p,'discards',[]),preparing=v.get('preparing',False),prepared=v.get('prepared',(True,True)),rules=rules,deck=kind,moves=moves,hand=[card_info(c) for c in v['hand']],
                face_up=[[card_info(c) for c in row] for row in v['face_up']],
                face_down=v['face_down'],opponent_hand=v['opponent_hand'],
                pile=[card_info(c) for c in v['pile'][-4:]],full_pile=[card_info(c) for c in v['pile']],pile_size=len(v['pile']),
                stock=v['stock'],burned=len(v['burned']),turn=p.turn,phase=v['phase'],
                legal_actions=v['legal_actions'],finished=p.finished,winner=p.winner,message=p.message,blocked=getattr(p,'blocked',False),repetitions=v.get('repetitions',0),can_claim_block=v.get('can_claim_block',False),
                remaining=v['remaining'],model=name,learning=state(),revelation=revelation,pile_event=pile_event)


if __name__=='__main__':
    try:
        request=json.loads(base64.b64decode(sys.argv[1],validate=True))
        print(json.dumps(process(request),ensure_ascii=False))
    except Exception as exc:
        print(json.dumps(dict(error=str(exc)),ensure_ascii=False));sys.exit(1)
