"""Matched counterfactuals at legally reached 10,10,3 positions, with stock remaining."""
import sys,json,time,copy,random,hashlib
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from games.shithead.rules import Partida,rango,RULES
from games.shithead.network import basico,aleatorio,load_policy
from games.shithead.inspection import card_name,describe_action

TARGET=100
MODEL=Path('games/shithead/models/blocked-faceup-v8/aprendido-20261220-031515-8e4acc41.npz')

def snapshot(g):
    return dict(player=g.turno,hands=[[card_name(c) for c in h] for h in g.manos],
                faceup=[[card_name(c) for c in h] for h in g.visibles],
                hidden=[sum(c is not None for c in h) for h in g.ocultas],
                stock=len(g.mazo),pile=[card_name(c) for c in g.monton],effective_rank=g.valor_monton())

def main():
    started=time.perf_counter();rng=random.Random(33117);model=load_policy(MODEL)
    cases=[];totals={k:Counter() for k in ('three','one_ten','two_tens')};scanned=0
    for n in range(20000):
        seed=1100000+n;g=Partida(seed,'francesa','classic',three_mode='transparent');prefix=[];scanned+=1
        for _ in range(150):
            if g.terminada or not g.mazo:break
            if not g.preparando and sorted(rango(c) for c in g.manos[g.turno])==[3,10,10]:
                actor=g.turno;tens=sorted(c for c in g.manos[actor] if rango(c)==10);three=next(c for c in g.manos[actor] if rango(c)==3)
                choices={'three':dict(tipo='jugar',cartas=[three]),'one_ten':dict(tipo='jugar',cartas=tens[:1]),'two_tens':dict(tipo='jugar',cartas=tens)}
                case=dict(seed=seed,player=actor,prefix=prefix,initial=snapshot(g),outcomes={})
                for name,action in choices.items():
                    fork=copy.deepcopy(g);trace=[];moves=[]
                    assert action in fork.legales()
                    for turn in range(1200):
                        move=action if turn==0 else model.elegir(fork.observar(fork.turno))
                        if len(cases)<8 and turn<200:
                            row=snapshot(fork);row.update(step=turn+1,action=describe_action(move));trace.append(row)
                        moves.append(move);fork.jugar(move)
                        if fork.terminada:break
                    result='win' if fork.ganador==actor else 'loss' if fork.terminada else 'truncated'
                    totals[name][result]+=1
                    case['outcomes'][name]=dict(result=result,turns=turn+1,moves=moves,trace=trace,trace_complete=len(trace)==len(moves),final=snapshot(fork))
                cases.append(case)
                if len(cases)%25==0:print('Cases',len(cases),'searched games',scanned,'results',totals,flush=True)
                break
            move=basico(g.observar(g.turno)) if rng.random()<.35 else aleatorio(g.observar(g.turno),rng)
            prefix.append(move);g.jugar(move)
        if len(cases)>=TARGET:break
    if not cases:raise RuntimeError('No matching positions found')
    output=dict(rules=RULES,deck='francesa',variant='classic',three_mode='transparent',target=TARGET,cases_found=len(cases),searched_games=scanned,model=str(MODEL),model_sha256=hashlib.sha256(MODEL.read_bytes()).hexdigest(),seconds=time.perf_counter()-started,totals=totals,method='One position per legal mixed random/heuristic game. Same complete state and draw order for all three branches. Only first action forced; frozen champion controls both seats afterwards. Unfinished games capped at 1200 actions. Exploratory conditional sample, not a proof or human-game frequency.',cases=cases)
    folder=Path('reports')/('ten-ten-three-'+time.strftime('%Y%m%d-%H%M%S'));folder.mkdir()
    (folder/'results.json').write_text(json.dumps(output,ensure_ascii=False))
    # Compact standalone viewer: results for all cases; step-by-step first 8 examples (up to 200 actions each).
    display=copy.deepcopy(output)
    for case in display['cases']:
        case.pop('prefix')
        for branch in case['outcomes'].values():branch.pop('moves')
    template='''<!doctype html><meta charset="utf-8"><title>10 · 10 · 3 — Comparación</title>
<style>body{background:#10221c;color:#e9f4ed;font:17px system-ui;max-width:1000px;margin:40px auto;padding:20px}select,button{padding:10px;margin:5px;background:#254b3b;color:white;border:1px solid #70ad8d;border-radius:8px}table{border-collapse:collapse;width:100%;margin:20px 0}td,th{text-align:left;padding:10px;border-bottom:1px solid #456}pre{white-space:pre-wrap;line-height:1.6}small{color:#b6cbbb}</style>
<h1>10 · 10 · 3, con mazo</h1><p>Misma posición y orden de robo. Cambia solo la primera jugada; después decide el mismo modelo para ambos jugadores.</p><div id="summary"></div>
<label>Posición <select id="cases"></select></label><label>Primera jugada <select id="branch"><option value="three">Jugar el 3</option><option value="one_ten">Jugar un 10</option><option value="two_tens">Jugar los dos 10</option></select></label><div id="result"></div><button id="prev">← Anterior</button><button id="next">Siguiente →</button><pre id="board"></pre><small>Las primeras ocho posiciones incluyen visor de hasta 200 jugadas por alternativa. El JSON conserva todas las secuencias. Las manos se muestran para analizar; el modelo no ve la mano rival.</small>
<script>const data=DATA;const labels={three:'Jugar el 3',one_ten:'Jugar un 10',two_tens:'Jugar los dos 10'}, outcomes={win:'Victoria',loss:'Derrota',truncated:'Límite de turnos'};let step=0;const cs=document.getElementById('cases'),bs=document.getElementById('branch');
document.getElementById('summary').innerHTML='<p>'+data.cases_found+' posiciones · '+(data.cases_found*3)+' continuaciones</p><table><tr><th>Jugada</th><th>Victorias</th><th>Derrotas</th><th>Sin terminar</th></tr>'+Object.entries(data.totals).map(([k,v])=>'<tr><td>'+labels[k]+'</td><td>'+(v.win||0)+'</td><td>'+(v.loss||0)+'</td><td>'+(v.truncated||0)+'</td></tr>').join('')+'</table>';
data.cases.forEach((c,i)=>{let o=document.createElement('option');o.value=i;o.textContent=(i+1)+' · semilla '+c.seed+' · mazo '+c.initial.stock+' · mesa '+(c.initial.effective_rank??'vacía');cs.appendChild(o)});
function render(){const c=data.cases[+cs.value],b=c.outcomes[bs.value],s=b.trace[step]||c.initial;document.getElementById('result').textContent=outcomes[b.result]+' · '+b.turns+' jugadas · jugador estudiado: '+(c.player+1);document.getElementById('board').textContent=(b.trace.length?'Paso '+(step+1)+': jugador '+(s.player+1)+' — '+s.action:'Posición inicial (secuencia completa en JSON)')+'\\n\\nMano 1: '+s.hands[0].join(', ')+'\\nMano 2: '+s.hands[1].join(', ')+'\\n\\nVisibles 1: '+s.faceup[0].join(', ')+'\\nVisibles 2: '+s.faceup[1].join(', ')+'\\nOcultas restantes: '+s.hidden.join(' / ')+'\\n\\nMontón: '+(s.pile.join(', ')||'vacío')+'\\nPor robar: '+s.stock;document.getElementById('prev').disabled=step===0;document.getElementById('next').disabled=step>=b.trace.length-1}
cs.onchange=bs.onchange=()=>{step=0;render()};document.getElementById('prev').onclick=()=>{step--;render()};document.getElementById('next').onclick=()=>{step++;render()};render();</script>'''
    (folder/'index.html').write_text(template.replace('DATA',json.dumps(display,ensure_ascii=False).replace('<','\\u003c')))
    print(json.dumps({k:v for k,v in output.items() if k!='cases'},ensure_ascii=False),flush=True);print(folder)
if __name__=='__main__':main()
