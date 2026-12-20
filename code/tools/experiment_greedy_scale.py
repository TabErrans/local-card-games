"""Nested 1k/10k greedy self-play study; frozen starting policy, no live model changes."""
import sys,json,time,random,gzip,hashlib,copy
from pathlib import Path
from collections import Counter
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from games.shithead.rules import Partida,RULES
from games.shithead.network import load_policy
from games.shithead.network_inventory import Red,entradas
from games.shithead.learning import activo,ruta_modelo
from games.shithead.training import ajustar,guardar


def state_key(g):
    # Full transition-relevant state. Move counters/messages affect only logs, not rules/policy.
    return (g.turno,tuple(g.preparadas),tuple(map(tuple,g.manos)),tuple(map(tuple,g.visibles)),
            tuple(map(tuple,g.ocultas)),tuple(g.mazo),tuple(g.monton),tuple(g.quemadas),tuple(g.monton_jugadores))


def config(seed,n):
    return Partida(seed,['francesa','espanola','espanola48'][n%3],['classic','auto_four'][(n//3)%2],three_mode=['transparent','copy_effect'][(n//6)%2])


def generate(root,name,total,start,policy):
    rng=random.Random(start);xs=[];ys=[];done=0;attempts=0;stats=Counter();prefix_size=None;prefix_stats=None
    with gzip.open(root/(name+'-games.jsonl.gz'),'wt',encoding='utf8') as log:
        while done<total:
            seed=start+attempts;g=config(seed,attempts);attempts+=1
            seen={};trajectories=[[],[]];moves=[];reason='turn_limit';cycle_period=None
            for turn in range(1200):
                key=state_key(g)
                if key in seen:
                    reason='cycle';cycle_period=turn-seen[key];break
                seen[key]=turn
                j=g.turno;v=g.observar(j);before=g.restantes(j);a=policy.elegir(v)
                x=entradas(v,a);g.jugar(a);moves.append(a)
                trajectories[j].append((x,.04*(before-g.restantes(j))))
                if g.terminada:reason='finished';break
            stats[reason]+=1
            log.write(json.dumps(dict(seed=seed,deck=g.tipo,variant=g.variante,three_mode=g.three_mode,winner=g.ganador,reason=reason,cycle_period=cycle_period,moves=moves))+'\n')
            if not g.terminada:continue
            done+=1;ex=[];target=[]
            for j,trajectory in enumerate(trajectories):
                value=1.0 if g.ganador==j else -1.0
                for x,reward in reversed(trajectory):
                    value=reward+.97*value;ex.append(x);target.append([value])
            ix=rng.sample(range(len(ex)),min(32,len(ex)))
            xs.append(np.stack([ex[i] for i in ix]));ys.append(np.array([target[i] for i in ix],dtype=np.float32))
            if done==1000:
                prefix_size=sum(len(a) for a in xs);prefix_stats=dict(completed=done,attempts=attempts,examples=prefix_size,**stats)
            if done%1000==0:print(name,done,'completed /',attempts,'attempts',dict(stats),flush=True)
    x=np.concatenate(xs);y=np.concatenate(ys)
    return x,y,dict(completed=done,attempts=attempts,examples=len(x),**stats),prefix_size,prefix_stats


def evaluate(a,b,start):
    counts=Counter();reasons=Counter();rows=[]
    for i in range(1000):
        g=config(start+i//2,i//2);seat=i%2;seen=set();reason='turn_limit'
        for turn in range(1200):
            key=state_key(g)
            if key in seen:reason='cycle';break
            seen.add(key);policy=a if g.turno==seat else b
            g.jugar(policy.elegir(g.observar(g.turno)))
            if g.terminada:reason='finished';break
        result='unfinished' if not g.terminada else 'a_wins' if g.ganador==seat else 'b_wins'
        counts[result]+=1;reasons[reason]+=1
        rows.append(dict(seed=start+i//2,a_seat=seat,result=result,reason=reason,turns=turn+1))
    return dict(games=1000,counts=counts,reasons=reasons,paired_seeds=True,rows=rows)


def main():
    started=time.perf_counter();root=Path('reports')/('greedy-1k-10k-'+time.strftime('%Y%m%d-%H%M%S'));root.mkdir()
    source=ruta_modelo(activo()['modelo']).resolve();original=load_policy(source);guardar(root/'original.npz',original.parametros)
    print('OUTPUT',root,'SOURCE',source,flush=True)
    x,y,train,n1,train1=generate(root,'training',10000,5000000,original)
    xv,yv,validation,_,_=generate(root,'validation',1000,6000000,original)
    np.savez_compressed(root/'experience.npz',x=x,y=y,xv=xv,yv=yv,prefix_1k=n1)
    report=dict(rules=RULES,epsilon=0,source=str(source),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),training_1k=train1,training_10k=train,validation=validation,epochs=20,automatic_activation=False,notes='Both seats always choose highest score. Same starting weights, 20 epochs, learning rate 0.0003; first 1000 completed games are a subset of 10000. 32 sampled transitions per completed game. Exact deterministic cycles and turn limits are unfinished, excluded from fitting. Validation and evaluation seeds disjoint.')
    candidates={}
    for label,count in [('1k',n1),('10k',len(x))]:
        print('Training',label,flush=True)
        ps,h=ajustar(original.parametros,x[:count],y[:count],xv,yv,epocas=20,tasa=.0003,include_initial=False)
        guardar(root/(label+'.npz'),ps);candidates[label]=Red(root/(label+'.npz'))
        report[label]=dict(mse=h,best_epoch=int(np.argmin(h[1:]))+1)
    (root/'training.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    for label,a,b in [('1k_vs_original',candidates['1k'],original),('10k_vs_original',candidates['10k'],original),('10k_vs_1k',candidates['10k'],candidates['1k'])]:
        print('Evaluating',label,flush=True);result=evaluate(a,b,7000000)
        (root/(label+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2));report[label]=result['counts'];print(label,dict(result['counts']),flush=True)
    report['seconds']=time.perf_counter()-started
    (root/'summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print('FINAL',json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
