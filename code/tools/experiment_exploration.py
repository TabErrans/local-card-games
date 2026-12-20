"""Frozen-policy epsilon-greedy experience; isolated candidate, held-out evaluation."""
import sys,json,time,uuid,random,gzip,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from games.shithead.rules import Game,RULES
from games.shithead.network import load_policy,BASE_MODEL
from games.shithead.network_inventory import Network,inputs
from games.shithead.learning import active,model_path
from games.shithead.training import fit,save
from games.shithead.inspection import describe_action

EPSILON=.20

def choose(view,policy,rng,explore):
    legal=[a for a in view['legal_actions'] if a['kind']!='pickup'] or view['legal_actions']
    sampled=explore and rng.random()<EPSILON
    return (rng.choice(legal) if sampled else policy.choose(view)),sampled

def generate(root,name,count,start_seed,policies):
    rng=random.Random(start_seed);xs=[];ys=[];done=0;attempts=0;stats=Counter();example=None
    with gzip.open(root/(name+'-games.jsonl.gz'),'wt',encoding='utf8') as log:
        while done<count:
            seed=start_seed+attempts;attempts+=1
            deck=['french','spanish','spanish48'][(attempts-1)%3]
            variant=['classic','auto_four'][((attempts-1)//3)%2]
            three=['transparent','copy_effect'][((attempts-1)//6)%2]
            opponent=(attempts-1)%len(policies);actor=attempts%2
            game=Game(seed,deck,variant,three_mode=three);trajectories=[[],[]];moves=[]
            for turn in range(1200):
                j=game.turn;view=game.observe(j);before=game.remaining(j)
                policy=policies[0] if j==actor else policies[opponent]
                action,sampled=choose(view,policy,rng,True)
                stats['decisions']+=1;stats['random_draws']+=int(sampled)
                if example is None and not game.preparing and len(view['legal_actions'])>=3:
                    options=view['legal_actions'];encoder=__import__(type(policy).__module__,fromlist=['inputs']).inputs
                    scores=policy.values(np.stack([encoder(view,a) for a in options])).reshape(-1)
                    example=dict(seed=seed,player=j,epsilon=EPSILON,options=[dict(action=describe_action(a),score=float(s)) for a,s in zip(options,scores)])
                x=inputs(view,action);game.play(action);moves.append(action)
                trajectories[j].append((x,.04*(before-game.remaining(j))))
                if game.finished:break
            log.write(json.dumps(dict(seed=seed,deck=deck,variant=variant,three_mode=three,opponent=opponent,actor=actor,winner=game.winner,moves=moves))+'\n')
            if not game.finished:
                stats['truncated']+=1;continue
            done+=1;ex=[];targets=[]
            for j,trajectory in enumerate(trajectories):
                value=1.0 if game.winner==j else -1.0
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
        seed=seed_start+i//2;seat=i%2;deck=['french','spanish','spanish48'][(i//2)%3]
        variant=['classic','auto_four'][(i//6)%2];three=['transparent','copy_effect'][(i//12)%2]
        g=Game(seed,deck,variant,three_mode=three)
        for turn in range(1200):
            p=candidate if g.turn==seat else opponent;g.play(p.choose(g.observe(g.turn)))
            if g.finished:break
        result='truncated' if not g.finished else 'candidate_wins' if g.winner==seat else 'opponent_wins'
        counts[result]+=1;rows.append(dict(seed=seed,seat=seat,deck=deck,variant=variant,three_mode=three,turns=turn+1,result=result))
    return dict(counts=counts,games=1000,paired_seeds=True,max_turns=1200,rows=rows)

def main():
    root=Path('reports')/('exploration-10k-'+time.strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:6]);root.mkdir()
    active_path=model_path(active()['model']).resolve();paths=[active_path,BASE_MODEL.resolve(),model_path('estratega_v1').resolve()]
    models=[load_policy(p) for p in paths];sources=[dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths]
    # Copy the exact starting weights so ongoing human learning cannot alter this experiment.
    save(root/'start.npz',models[0].parameters)
    start=time.perf_counter();print('OUTPUT',root,flush=True)
    x,y,train,example=generate(root,'training',10000,2000000,models)
    xv,yv,validation,_=generate(root,'validation',1000,3000000,models)
    np.savez_compressed(root/'experience.npz',x=x,y=y,xv=xv,yv=yv)
    print('Training 20 epochs; current game model unchanged',flush=True)
    weights,history=fit(models[0].parameters,x,y,xv,yv,epochs=20,rate=.0003,include_initial=False)
    save(root/'candidate.npz',weights);candidate=Network(root/'candidate.npz')
    report=dict(rules=RULES,epsilon=EPSILON,sources=sources,training=train,validation=validation,example=example,epochs=20,best_epoch=int(np.argmin(history[1:]))+1,mse=history,automatic_activation=False,notes='Both seats explore at 20%; uniform legal action draw includes greedy action. Frozen adaptive against self/base/Estratega. 32 sampled transitions per completed game; incomplete games excluded from training. Greedy evaluation on disjoint seeds.')
    (root/'training.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    for name,opponent in [('base',models[1]),('strategist',models[2]),('starting_adaptive',models[0])]:
        print('Evaluating against',name,flush=True)
        result=evaluate(candidate,opponent,4000000)
        (root/('versus-'+name+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2))
        report[name]=result['counts'];print(name,dict(result['counts']),flush=True)
    report['seconds']=time.perf_counter()-start
    (root/'summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print('FINAL',json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
