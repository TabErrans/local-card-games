"""Paired head-to-head: same champion weights, only save-three-on-five filter differs."""
import sys,json,time,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from games.shithead.network_inventory import Red as Champion
from games.shithead.policy_save_three import Red as Filtered
from games.shithead.rules import Partida,RULES

path=Path('games/shithead/models/blocked-faceup-v8/aprendido-20261220-031515-8e4acc41.npz')
champion=Champion(path);filtered=Filtered(path)
counts=dict(filtered_wins=0,champion_wins=0,truncated=0);rows=[];start=time.perf_counter()
for i in range(1000):
    seed=980000+i//2;seat=i%2;deck=['francesa','espanola','espanola48'][(i//2)%3]
    variant=['classic','auto_four'][(i//6)%2];three_mode=['transparent','copy_effect'][(i//12)%2]
    game=Partida(seed,deck,variant,three_mode=three_mode);before=filtered.changed
    for turn in range(1200):
        policy=filtered if game.turno==seat else champion
        game.jugar(policy.elegir(game.observar(game.turno)))
        if game.terminada:break
    outcome='truncated' if not game.terminada else 'filtered_wins' if game.ganador==seat else 'champion_wins'
    counts[outcome]+=1
    rows.append(dict(seed=seed,filtered_seat=seat,deck=deck,variant=variant,three_mode=three_mode,result=outcome,turns=turn+1,changed=filtered.changed-before))
    if (i+1)%250==0:print(i+1,counts,flush=True)
result=dict(rules=RULES,model=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),games=1000,paired_seeds=True,max_turns=1200,seconds=time.perf_counter()-start,changed_decisions=filtered.changed,games_with_changes=sum(r['changed']>0 for r in rows),**counts,rows=rows)
target=Path('reports')/('save-three-'+time.strftime('%Y%m%d-%H%M%S')+'.json')
with target.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2)
print(json.dumps({k:v for k,v in result.items() if k!='rows'}),flush=True);print(target)
