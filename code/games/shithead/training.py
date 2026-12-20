"""Initial local training on Shithead matches, without networking or APIs."""
import argparse
from engine import serialization as json
from pathlib import Path
import random
import numpy as np
from .rules import Game
from .network import inputs,Network,basic,random_policy,BASE_MODEL,FEATURE_COUNT
from .dataset import match_examples


def generate(start,count,max_examples=350000,encoder=inputs):
    rng=random.Random(start);xs=[];ys=[];finished_games=0;discarded=0
    for n in range(count):
        seed=start+n;kind=['french','spanish','spanish48'][n%3];variant=['classic','auto_four'][(n//3)%2];three_mode=['transparent','copy_effect'][(n//6)%2];p=Game(seed,kind,variant,three_mode=three_mode);move=[]
        for _ in range(1200):
            v=p.observe(p.turn)
            a=basic(v) if rng.random()<.65 else random_policy(v,rng)
            move.append(a);p.play(a)
            if p.finished: break
        if not p.finished: discarded+=1;continue
        finished_games+=1
        x,y=match_examples(seed,move,kind,variant,three_mode,encoder=encoder)
        # Sample throughout each match rather than concentrating on early moves.
        limit=max(8,max_examples//count)
        preparation=list(np.flatnonzero(x[:,24]>0))
        others=[i for i in range(len(x)) if i not in preparation]
        indices=preparation+rng.sample(others,min(max(0,limit-len(preparation)),len(others)))
        xs.append(x[indices]);ys.append(y[indices])
        if (n+1)%1000==0:print(f'Generated {n+1}/{count} games',flush=True)
    return np.concatenate(xs),np.concatenate(ys),dict(finished_games=finished_games,truncated=discarded)


def fit(parameters,x,y,xv,yv,epochs=40,rate=.001,include_initial=True):
    ps=[p.copy() for p in parameters];rng=np.random.default_rng(42)
    moments=[np.zeros_like(p) for p in ps];variances=[p.copy() for p in moments]
    best=float('inf');best_cards=None;history=[];t=0
    for epoch in range(epochs+1):
        if epoch:
            indices=rng.permutation(len(x))
            for start in range(0,len(indices),512):
                ix=indices[start:start+512];xb=x[ix];yb=y[ix]
                h=np.tanh(xb@ps[0]+ps[1]);d=2*(h@ps[2]+ps[3]-yb)/len(ix)
                dh=(d@ps[2].T)*(1-h*h)
                gs=[xb.T@dh,dh.sum(0),h.T@d,d.sum(0)]
                t+=1
                for i,g in enumerate(gs):
                    moments[i]=.9*moments[i]+.1*g;variances[i]=.999*variances[i]+.001*g*g
                    ps[i]-=rate*(moments[i]/(1-.9**t))/(np.sqrt(variances[i]/(1-.999**t))+1e-8)
        pred=np.tanh(xv@ps[0]+ps[1])@ps[2]+ps[3]
        loss=float(np.mean((pred-yv)**2));history.append(loss)
        if (epoch or include_initial) and loss<best:best=loss;best_cards=[p.copy() for p in ps]
        if epoch%10==0:print(f'Epoch {epoch}: validation MSE {loss:.5f}',flush=True)
    return best_cards,history


def save(path,ps):
    with Path(path).open('xb') as f:np.savez(f,**dict(zip(('w1','b1','w2','b2'),ps)))


def evaluate(red,opponent,start,count=100):
    rng=random.Random(start);wins=losses=truncated=0
    for n in range(count):
        p=Game(start+n,['french','spanish','spanish48'][n%3],['classic','auto_four'][(n//2)%2]);network_player=n%2
        for _ in range(1200):
            v=p.observe(p.turn)
            a=red.choose(v) if p.turn==network_player else (basic(v) if opponent=='basic' else random_policy(v,rng))
            p.play(a)
            if p.finished:break
        if not p.finished:truncated+=1
        elif p.winner==network_player:wins+=1
        else:losses+=1
    return dict(matches=count,wins=wins,losses=losses,truncated=truncated)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--matches',type=int,default=10000)
    args=parser.parse_args()
    BASE_MODEL.parent.mkdir(parents=True,exist_ok=True)
    if BASE_MODEL.exists():raise SystemExit('The initial model already exists; preserve it.')
    x,y,summary=generate(1000,args.matches)
    xv,yv,view_summary=generate(100000,500,20000)
    rng=np.random.default_rng(42)
    ps=[rng.normal(0,.2,(FEATURE_COUNT,32)).astype(np.float32),np.zeros(32,dtype=np.float32),rng.normal(0,.15,(32,1)).astype(np.float32),np.zeros(1,dtype=np.float32)]
    ps,history=fit(ps,x,y,xv,yv)
    save(BASE_MODEL,ps)
    # Retain simulated experience to mix with human matches.
    with BASE_MODEL.with_name('experience_v6.npz').open('xb') as f:
        np.savez_compressed(f,x=x,y=y,xv=xv,yv=yv)
    report=dict(game_name='shithead',variants=['classic','auto_four'],requested_matches=args.matches,simulations=summary,
                 validation=view_summary,examples=len(x),setup_examples=int(np.sum(x[:,24]>0)),validation_mse=history,
                 target='Discounted final-outcome and card-progress return; no hidden information',
                 evaluation={r:evaluate(Network(),r,200000+10000*i) for i,r in enumerate(['random_policy','basic'])})
    BASE_MODEL.with_suffix('.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report['evaluation'],indent=2),flush=True)


if __name__=='__main__':main()
