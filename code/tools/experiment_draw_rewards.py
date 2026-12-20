"""Matched draw-cost sweep, terminal outcome targets, isolated candidates."""
import sys,json,time,gzip,random,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from games.shithead.rules import Partida,RULES
from games.shithead.network import load_policy,MODELO_BASE
from games.shithead.network_inventory import Red,entradas
from games.shithead.training import ajustar,guardar
from tools.experiment_greedy_scale import state_key,config

SOURCE=Path('reports/greedy-1k-10k-20261220-034524')
COSTS=[0.0,-0.1,-0.2,-0.5]

def dataset(path,seed):
    rng=random.Random(seed);xs=[];ys=[];dw=[];counts=Counter()
    with gzip.open(path,'rt') as f:
        for line in f:
            record=json.loads(line);reason=record['reason']
            if reason not in ('finished','cycle'):
                counts['excluded_turn_limit']+=1;continue
            g=Partida(record['seed'],record['deck'],record['variant'],three_mode=record['three_mode'])
            trajectories=[[],[]];seen=set()
            for a in record['moves']:
                seen.add(state_key(g));j=g.turno
                trajectories[j].append(entradas(g.observar(j),a));g.jugar(a)
            if reason=='cycle':assert not g.terminada and state_key(g) in seen
            else:assert g.terminada and g.ganador==record['winner']
            counts[reason]+=1;ex=[];target=[];draw=[]
            for j,tr in enumerate(trajectories):
                terminal=0.0 if reason=='cycle' else 1.0 if g.ganador==j else -1.0
                for i,x in enumerate(reversed(tr)):
                    discount=.97**i
                    ex.append(x);target.append([terminal*discount]);draw.append([discount if reason=='cycle' else 0.0])
            ix=rng.sample(range(len(ex)),min(32,len(ex)))
            xs.append(np.stack([ex[i] for i in ix]));ys.append(np.array([target[i] for i in ix],np.float32));dw.append(np.array([draw[i] for i in ix],np.float32))
    x=np.concatenate(xs);y=np.concatenate(ys);d=np.concatenate(dw)
    return x,y,d,dict(counts,examples=len(x))

def evaluate(a,b,start,count):
    counts=Counter(win=0,loss=0,draw=0,inconclusive=0);rows=[]
    for i in range(count):
        g=config(start+i//2,i//2);seat=i%2;seen=set();reason='inconclusive'
        for turn in range(1200):
            key=state_key(g)
            if key in seen:reason='draw';break
            seen.add(key);policy=a if g.turno==seat else b
            g.jugar(policy.elegir(g.observar(g.turno)))
            if g.terminada:reason='win' if g.ganador==seat else 'loss';break
        counts[reason]+=1;rows.append(dict(seed=start+i//2,seat=seat,result=reason,turns=turn+1))
    return dict(counts=counts,games=count,rows=rows)

def main():
    started=time.perf_counter();root=Path('reports')/('draw-rewards-'+time.strftime('%Y%m%d-%H%M%S'));root.mkdir()
    print('OUTPUT',root,flush=True)
    print('Replaying saved training/validation, including verified cycles',flush=True)
    x,y,d,train=dataset(SOURCE/'training-games.jsonl.gz',1291)
    xv,yv,dv,val=dataset(SOURCE/'validation-games.jsonl.gz',1292)
    original=Red(SOURCE/'original.npz');base=load_policy(MODELO_BASE)
    report=dict(rules=RULES,source=str(SOURCE),source_sha256=hashlib.sha256((SOURCE/'original.npz').read_bytes()).hexdigest(),costs=COSTS,train=train,validation=val,epochs=20,discount=.97,notes='Terminal-only reward: win +1, loss -1, verified deterministic cycle draw cost. No intermediate card-count bonus. Identical samples, initial weights, epochs and screening seeds across candidates. Turn-limit cases excluded. Screening chooses most wins (not MSE or completed-game win rate); fresh held-out seeds used for final testing.',candidates=[],automatic_activation=False)
    for cost in COSTS:
        label=str(cost).replace('-','minus').replace('.','_')
        print('Training draw cost',cost,flush=True)
        ps,h=ajustar(original.parametros,x,y+cost*d,xv,yv+cost*dv,epocas=20,tasa=.0003,include_initial=False)
        path=root/('draw-'+label+'.npz');guardar(path,ps);model=Red(path)
        record=dict(cost=cost,model=str(path),mse=h,best_epoch=int(np.argmin(h[1:]))+1)
        for name,opponent in [('base',base),('original',original)]:
            result=evaluate(model,opponent,8000000,500)
            (root/(label+'-screen-'+name+'.json')).write_text(json.dumps(result,ensure_ascii=False))
            record[name]=result['counts'];print('Screen',cost,name,dict(result['counts']),flush=True)
        report['candidates'].append(record)
        (root/'progress.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    best=max(report['candidates'],key=lambda r:(r['base']['win']+r['original']['win'],-r['base']['loss']-r['original']['loss']))
    report['selected_cost']=best['cost'];candidate=Red(best['model']);report['final']={}
    for name,a,b in [('selected_vs_base',candidate,base),('selected_vs_original',candidate,original),('original_vs_base',original,base)]:
        print('Held-out evaluation',name,flush=True)
        result=evaluate(a,b,9000000,1000)
        (root/(name+'.json')).write_text(json.dumps(result,ensure_ascii=False))
        report['final'][name]=result['counts'];print(name,dict(result['counts']),flush=True)
    report['seconds']=time.perf_counter()-started
    (root/'summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print('FINAL',json.dumps({k:v for k,v in report.items() if k!='candidates'},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
