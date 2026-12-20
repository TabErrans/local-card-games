"""Frozen-policy epsilon-greedy experience; isolated candidate, held-out evaluation."""
import sys,json,time,uuid,random,gzip,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from games.shithead.rules import Partida,RULES
from games.shithead.network import load_policy,MODELO_BASE
from games.shithead.network_inventory import Red,entradas
from games.shithead.learning import activo,ruta_modelo
from games.shithead.training import ajustar,guardar
from games.shithead.inspection import describe_action

EPSILON=.20

def choose(view,policy,rng,explore):
    legal=[a for a in view['legales'] if a['tipo']!='recoger'] or view['legales']
    sampled=explore and rng.random()<EPSILON
    return (rng.choice(legal) if sampled else policy.elegir(view)),sampled

def generate(root,name,count,start_seed,policies):
    rng=random.Random(start_seed);xs=[];ys=[];done=0;attempts=0;stats=Counter();example=None
    with gzip.open(root/(name+'-games.jsonl.gz'),'wt',encoding='utf8') as log:
        while done<count:
            seed=start_seed+attempts;attempts+=1
            deck=['francesa','espanola','espanola48'][(attempts-1)%3]
            variant=['classic','auto_four'][((attempts-1)//3)%2]
            three=['transparent','copy_effect'][((attempts-1)//6)%2]
            opponent=(attempts-1)%len(policies);actor=attempts%2
            game=Partida(seed,deck,variant,three_mode=three);trajectories=[[],[]];moves=[]
            for turn in range(1200):
                j=game.turno;view=game.observar(j);before=game.restantes(j)
                policy=policies[0] if j==actor else policies[opponent]
                action,sampled=choose(view,policy,rng,True)
                stats['decisions']+=1;stats['random_draws']+=int(sampled)
                if example is None and not game.preparando and len(view['legales'])>=3:
                    options=view['legales'];encoder=__import__(type(policy).__module__,fromlist=['entradas']).entradas
                    scores=policy.valores(np.stack([encoder(view,a) for a in options])).reshape(-1)
                    example=dict(seed=seed,player=j,epsilon=EPSILON,options=[dict(action=describe_action(a),score=float(s)) for a,s in zip(options,scores)])
                x=entradas(view,action);game.jugar(action);moves.append(action)
                trajectories[j].append((x,.04*(before-game.restantes(j))))
                if game.terminada:break
            log.write(json.dumps(dict(seed=seed,deck=deck,variant=variant,three_mode=three,opponent=opponent,actor=actor,winner=game.ganador,moves=moves))+'\n')
            if not game.terminada:
                stats['truncated']+=1;continue
            done+=1;ex=[];targets=[]
            for j,trajectory in enumerate(trajectories):
                value=1.0 if game.ganador==j else -1.0
                for x,reward in reversed(trajectory):
                    value=reward+.97*value;ex.append(x);targets.append([value])
            indices=rng.sample(range(len(ex)),min(32,len(ex)))
            xs.append(np.stack([ex[i] for i in indices]));ys.append(np.array([targets[i] for i in indices],dtype=np.float32))
            if done%1000==0:print(name,done,'completed /',attempts,'attempted',flush=True)
    x=np.concatenate(xs);y=np.concatenate(ys)
    return x,y,dict(completed=done,attempts=attempts,examples=len(x),**stats),example

def evaluate(candidate,opponent,seed_start):
    rows=[];counts=Counter()
    for i in range(1000):
        seed=seed_start+i//2;seat=i%2;deck=['francesa','espanola','espanola48'][(i//2)%3]
        variant=['classic','auto_four'][(i//6)%2];three=['transparent','copy_effect'][(i//12)%2]
        g=Partida(seed,deck,variant,three_mode=three)
        for turn in range(1200):
            p=candidate if g.turno==seat else opponent;g.jugar(p.elegir(g.observar(g.turno)))
            if g.terminada:break
        result='truncated' if not g.terminada else 'candidate_wins' if g.ganador==seat else 'opponent_wins'
        counts[result]+=1;rows.append(dict(seed=seed,seat=seat,deck=deck,variant=variant,three_mode=three,turns=turn+1,result=result))
    return dict(counts=counts,games=1000,paired_seeds=True,max_turns=1200,rows=rows)

def main():
    root=Path('reports')/('exploration-10k-'+time.strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:6]);root.mkdir()
    active_path=ruta_modelo(activo()['modelo']).resolve();paths=[active_path,MODELO_BASE.resolve(),ruta_modelo('estratega_v1').resolve()]
    models=[load_policy(p) for p in paths];sources=[dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths]
    # Copy the exact starting weights so ongoing human learning cannot alter this experiment.
    guardar(root/'start.npz',models[0].parametros)
    start=time.perf_counter();print('OUTPUT',root,flush=True)
    x,y,train,example=generate(root,'training',10000,2000000,models)
    xv,yv,validation,_=generate(root,'validation',1000,3000000,models)
    np.savez_compressed(root/'experience.npz',x=x,y=y,xv=xv,yv=yv)
    print('Training 20 epochs; current game model unchanged',flush=True)
    weights,history=ajustar(models[0].parametros,x,y,xv,yv,epocas=20,tasa=.0003,include_initial=False)
    guardar(root/'candidate.npz',weights);candidate=Red(root/'candidate.npz')
    report=dict(rules=RULES,epsilon=EPSILON,sources=sources,training=train,validation=validation,example=example,epochs=20,best_epoch=int(np.argmin(history[1:]))+1,mse=history,automatic_activation=False,notes='Both seats explore at 20%; uniform legal action draw includes greedy action. Frozen adaptive against self/base/Estratega. 32 sampled transitions per completed game; incomplete games excluded from training. Greedy evaluation on disjoint seeds.')
    (root/'training.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    for name,opponent in [('base',models[1]),('estratega',models[2]),('starting_adaptive',models[0])]:
        print('Evaluating against',name,flush=True)
        result=evaluate(candidate,opponent,4000000)
        (root/('versus-'+name+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2))
        report[name]=result['counts'];print(name,dict(result['counts']),flush=True)
    report['seconds']=time.perf_counter()-start
    (root/'summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print('FINAL',json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
