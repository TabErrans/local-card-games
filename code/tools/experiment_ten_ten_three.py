"""Matched counterfactuals at legally reached 10,10,3 positions, with stock remaining."""
import sys,json,time,copy,random,hashlib
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from games.shithead.rules import Game,card_rank,RULES
from games.shithead.network import basic,random_policy,load_policy
from games.shithead.inspection import card_name,describe_action

TARGET=100
MODEL=Path('games/shithead/models/blocked-faceup-v8/aprendido-20261220-031515-8e4acc41.npz')

def snapshot(g):
    return dict(player=g.turn,hands=[[card_name(c) for c in h] for h in g.hands],
                faceup=[[card_name(c) for c in h] for h in g.face_up],
                hidden=[sum(c is not None for c in h) for h in g.face_down],
                stock=len(g.stock),pile=[card_name(c) for c in g.pile],effective_rank=g.pile_rank())

def main():
    started=time.perf_counter();rng=random.Random(33117);model=load_policy(MODEL)
    cases=[];totals={k:Counter() for k in ('three','one_ten','two_tens')};scanned=0
    for n in range(20000):
        seed=1100000+n;g=Game(seed,'french','classic',three_mode='transparent');prefix=[];scanned+=1
        for _ in range(150):
            if g.finished or not g.stock:break
            if not g.preparing and sorted(card_rank(c) for c in g.hands[g.turn])==[3,10,10]:
                actor=g.turn;tens=sorted(c for c in g.hands[actor] if card_rank(c)==10);three=next(c for c in g.hands[actor] if card_rank(c)==3)
                choices={'three':dict(kind='play',cards=[three]),'one_ten':dict(kind='play',cards=tens[:1]),'two_tens':dict(kind='play',cards=tens)}
                case=dict(seed=seed,player=actor,prefix=prefix,initial=snapshot(g),outcomes={})
                for name,action in choices.items():
                    fork=copy.deepcopy(g);trace=[];moves=[]
                    assert action in fork.legal_actions()
                    for turn in range(1200):
                        move=action if turn==0 else model.choose(fork.observe(fork.turn))
                        if len(cases)<8 and turn<200:
                            row=snapshot(fork);row.update(step=turn+1,action=describe_action(move));trace.append(row)
                        moves.append(move);fork.play(move)
                        if fork.finished:break
                    result='win' if fork.winner==actor else 'loss' if fork.finished else 'truncated'
                    totals[name][result]+=1
                    case['outcomes'][name]=dict(result=result,turns=turn+1,moves=moves,trace=trace,trace_complete=len(trace)==len(moves),final=snapshot(fork))
                cases.append(case)
                if len(cases)%25==0:print('Cases',len(cases),'searched games',scanned,'results',totals,flush=True)
                break
            move=basic(g.observe(g.turn)) if rng.random()<.35 else random_policy(g.observe(g.turn),rng)
            prefix.append(move);g.play(move)
        if len(cases)>=TARGET:break
    if not cases:raise RuntimeError('No matching positions found')
    output=dict(rules=RULES,deck='french',variant='classic',three_mode='transparent',target=TARGET,cases_found=len(cases),searched_games=scanned,model=str(MODEL),model_sha256=hashlib.sha256(MODEL.read_bytes()).hexdigest(),seconds=time.perf_counter()-started,totals=totals,method='One position per legal mixed random/heuristic game. Same complete state and draw order for all three branches. Only first action forced; frozen champion controls both seats afterwards. Unfinished games capped at 1200 actions. Exploratory conditional sample, not a proof or human-game frequency.',cases=cases)
    folder=Path('reports')/('ten-ten-three-'+time.strftime('%Y%m%d-%H%M%S'));folder.mkdir()
    (folder/'results.json').write_text(json.dumps(output,ensure_ascii=False))
    # Compact standalone viewer: results for all cases; step-by-step first 8 examples (up to 200 actions each).
    display=copy.deepcopy(output)
    for case in display['cases']:
        case.pop('prefix')
        for branch in case['outcomes'].values():branch.pop('moves')
    template="""<!doctype html><meta charset="utf-8"><title>10 · 10 · 3 — Comparison</title>
<style>body{background:#10221c;color:#e9f4ed;font:17px system-ui;max-width:1000px;margin:40px auto;padding:20px}select,button{padding:10px;margin:5px;background:#254b3b;color:white;border:1px solid #70ad8d;border-radius:8px}table{border-collapse:collapse;width:100%;margin:20px 0}td,th{text-align:left;padding:10px;border-bottom:1px solid #456}pre{white-space:pre-wrap;line-height:1.6}small{color:#b6cbbb}</style>
<h1>10 · 10 · 3, with stock</h1><p>Same position and draw order. Only the first move changes; the same model then controls both players.</p><div id="summary"></div>
<label>Position <select id="cases"></select></label><label>First move <select id="branch"><option value="three">Play the 3</option><option value="one_ten">Play one 10</option><option value="two_tens">Play both 10s</option></select></label><div id="result"></div><button id="prev">← Previous</button><button id="next">Next →</button><pre id="board"></pre><small>The first eight positions include a viewer for up to 200 moves per alternative. JSON retains every sequence. Hands are shown for analysis; the model cannot see the opposing hand.</small>
<script>const data=DATA;const labels={three:'Play the 3',one_ten:'Play one 10',two_tens:'Play both 10s'}, outcomes={win:'Win',loss:'Loss',truncated:'Turn limit'};let step=0;const cs=document.getElementById('cases'),bs=document.getElementById('branch');
document.getElementById('summary').innerHTML='<p>'+data.cases_found+' positions · '+(data.cases_found*3)+' continuations</p><table><tr><th>Move</th><th>Wins</th><th>Losses</th><th>Unfinished</th></tr>'+Object.entries(data.totals).map(([k,v])=>'<tr><td>'+labels[k]+'</td><td>'+(v.win||0)+'</td><td>'+(v.loss||0)+'</td><td>'+(v.truncated||0)+'</td></tr>').join('')+'</table>';
data.cases.forEach((c,i)=>{let o=document.createElement('option');o.value=i;o.textContent=(i+1)+' · seed '+c.seed+' · stock '+c.initial.stock+' · table '+(c.initial.effective_rank??'empty');cs.appendChild(o)});
function render(){const c=data.cases[+cs.value],b=c.outcomes[bs.value],s=b.trace[step]||c.initial;document.getElementById('result').textContent=outcomes[b.result]+' · '+b.turns+' moves · studied player: '+(c.player+1);document.getElementById('board').textContent=(b.trace.length?'Step '+(step+1)+': player '+(s.player+1)+' — '+s.action:'Initial position (complete sequence in JSON)')+'\n\nHand 1: '+s.hands[0].join(', ')+'\nHand 2: '+s.hands[1].join(', ')+'\n\nFace-up 1: '+s.faceup[0].join(', ')+'\nFace-up 2: '+s.faceup[1].join(', ')+'\nRemaining hidden cards: '+s.hidden.join(' / ')+'\n\nPile: '+(s.pile.join(', ')||'empty')+'\nLeft to draw: '+s.stock;document.getElementById('prev').disabled=step===0;document.getElementById('next').disabled=step>=b.trace.length-1}
cs.onchange=bs.onchange=()=>{step=0;render()};document.getElementById('prev').onclick=()=>{step--;render()};document.getElementById('next').onclick=()=>{step++;render()};render();</script>"""
    (folder/'index.html').write_text(template.replace('DATA',json.dumps(display,ensure_ascii=False).replace('<','\\u003c')))
    print(json.dumps({k:v for k,v in output.items() if k!='cases'},ensure_ascii=False),flush=True);print(folder)
if __name__=='__main__':main()
