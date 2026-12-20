"""Read-only split statistics from saved human games and reproducible comparisons."""
import json,sys
from pathlib import Path
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from games.shithead.rules import Game,card_rank
from games.shithead.rules_v6 import Game as V6
from games.shithead.rules_v7 import Game as V7
from games.shithead.network import Network,BASE
from games.shithead.network_inventory import Network as InventoryNetwork

CLASSES={'blocked-faceup-v8':Game,'automatic-pickup-v7':V7,'seven-inclusive-v6':V6}
def game(rules,seed,deck,variant,three='transparent'):
    cls=CLASSES[rules]
    return cls(seed,deck,variant,**({} if cls is V6 else {'three_mode':three}))

def count(g,a,stats):
    if a['kind']!='play':return
    phase=g.phase(g.turn)
    source=g.hands[g.turn] if phase=='hand' else g.face_up[g.turn]
    rank=card_rank(a['cards'][0]);held=sum(card_rank(c)==rank for c in source);played=len(a['cards'])
    if held<2:return
    row=stats.setdefault(f'{phase}/{rank}',Counter())
    row['opportunities']+=1;row['split' if played<held else 'whole']+=1
    row[f'{held}->{played}']+=1

def main():
    output={'definition':'For the rank actually played: split if fewer cards played than held of that rank; hand and face-up separate. Hidden reveals and automatic discards excluded.','human':{},'comparisons':[],'excluded':[],'training':'Training buffers store sampled feature vectors, not complete trajectories or group sizes; exact historical training split rates cannot be recovered.'}
    for path in sorted((BASE/'data').glob('**/matches/*.json')):
        d=json.loads(path.read_text());rules=d.get('rules')
        if rules not in CLASSES:
            output['excluded'].append(str(path));continue
        g=game(rules,d['seed'],d.get('deck','french'),d.get('variant','classic'),d.get('three_mode','transparent'))
        key=rules+'/'+d.get('model','initial');record=output['human'].setdefault(key,{'games':0,'ranks':{}});record['games']+=1
        for a in d['moves']:
            if g.turn==1:count(g,a,record['ranks'])
            g.play(a)
    for path in sorted((BASE/'data').glob('**/comparisons/result-*.json')):
        d=json.loads(path.read_text());rules=d['rules'];candidate=Path(d['candidate'])
        if not candidate.is_absolute():candidate=path.parent/candidate
        base=Network();learned=Network(candidate)
        if learned.parameters[0].shape[0]==78:learned=InventoryNetwork(candidate)
        stats={'source':str(path),'rules':rules,'human_matches':d.get('human_matches_for_candidate'),'games':len(d['rows']),'base':{},'learned':{},'replay_mismatches':0}
        for row in d['rows']:
            g=game(rules,row['seed'],row['deck'],row['variant'],row.get('three_mode','transparent'))
            seat=row['learned_seat']
            for turn in range(d['max_turns']):
                is_learned=g.turn==seat
                a=(learned if is_learned else base).choose(g.observe(g.turn))
                count(g,a,stats['learned' if is_learned else 'base']);g.play(a)
                if g.finished:break
            result='truncated' if not g.finished else 'learned_wins' if g.winner==seat else 'base_wins'
            if result!=row['result'] or turn+1!=row['turns']:stats['replay_mismatches']+=1
        output['comparisons'].append(stats)
        print('Replayed',path.name,'mismatches',stats['replay_mismatches'],flush=True)
    target=Path('reports/split-statistics.json');target.write_text(json.dumps(output,ensure_ascii=False,indent=2))
    print(target)
if __name__=='__main__':main()
