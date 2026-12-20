"""Read-only split statistics from saved human games and reproducible comparisons."""
import json,sys
from pathlib import Path
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from games.shithead.rules import Partida,rango
from games.shithead.rules_v6 import Partida as V6
from games.shithead.rules_v7 import Partida as V7
from games.shithead.network import Red,BASE
from games.shithead.network_inventory import Red as InventoryNetwork

CLASSES={'blocked-faceup-v8':Partida,'automatic-pickup-v7':V7,'seven-inclusive-v6':V6}
def game(rules,seed,deck,variant,three='transparent'):
    cls=CLASSES[rules]
    return cls(seed,deck,variant,**({} if cls is V6 else {'three_mode':three}))

def count(g,a,stats):
    if a['tipo']!='jugar':return
    phase=g.fase(g.turno)
    source=g.manos[g.turno] if phase=='mano' else g.visibles[g.turno]
    rank=rango(a['cartas'][0]);held=sum(rango(c)==rank for c in source);played=len(a['cartas'])
    if held<2:return
    row=stats.setdefault(f'{phase}/{rank}',Counter())
    row['opportunities']+=1;row['split' if played<held else 'whole']+=1
    row[f'{held}->{played}']+=1

def main():
    output={'definition':'For the rank actually played: split if fewer cards played than held of that rank; hand and face-up separate. Hidden reveals and automatic discards excluded.','human':{},'comparisons':[],'excluded':[],'training':'Training buffers store sampled feature vectors, not complete trajectories or group sizes; exact historical training split rates cannot be recovered.'}
    for path in sorted((BASE/'data').glob('**/matches/*.json')):
        d=json.loads(path.read_text());rules=d.get('reglas')
        if rules not in CLASSES:
            output['excluded'].append(str(path));continue
        g=game(rules,d['semilla'],d.get('baraja','francesa'),d.get('variante','classic'),d.get('three_mode','transparent'))
        key=rules+'/'+d.get('modelo','inicial');record=output['human'].setdefault(key,{'games':0,'ranks':{}});record['games']+=1
        for a in d['movimientos']:
            if g.turno==1:count(g,a,record['ranks'])
            g.jugar(a)
    for path in sorted((BASE/'data').glob('**/comparisons/result-*.json')):
        d=json.loads(path.read_text());rules=d['rules'];candidate=Path(d['candidate'])
        if not candidate.is_absolute():candidate=path.parent/candidate
        base=Red();learned=Red(candidate)
        if learned.parametros[0].shape[0]==78:learned=InventoryNetwork(candidate)
        stats={'source':str(path),'rules':rules,'human_matches':d.get('human_matches_for_candidate'),'games':len(d['rows']),'base':{},'learned':{},'replay_mismatches':0}
        for row in d['rows']:
            g=game(rules,row['seed'],row['deck'],row['variant'],row.get('three_mode','transparent'))
            seat=row['learned_seat']
            for turn in range(d['max_turns']):
                is_learned=g.turno==seat
                a=(learned if is_learned else base).elegir(g.observar(g.turno))
                count(g,a,stats['learned' if is_learned else 'base']);g.jugar(a)
                if g.terminada:break
            result='truncated' if not g.terminada else 'learned_wins' if g.ganador==seat else 'base_wins'
            if result!=row['result'] or turn+1!=row['turns']:stats['replay_mismatches']+=1
        output['comparisons'].append(stats)
        print('Replayed',path.name,'mismatches',stats['replay_mismatches'],flush=True)
    target=Path('reports/split-statistics.json');target.write_text(json.dumps(output,ensure_ascii=False,indent=2))
    print(target)
if __name__=='__main__':main()
