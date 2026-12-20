"""Local match generation, training and held-out evaluation."""
import argparse
from engine import serialization as json
from pathlib import Path
import random
import numpy as np
from games.brisca.rules import Game, second_card_wins
from games.brisca.network import inputs, Network, MODEL


def examples(start, count):
    x, y = [], []
    rng = random.Random(start)
    for seed in range(start, start+count):
        p = Game(seed)
        pending = []
        while not p.finished:
            j = p.turn
            view = p.observe(j)
            c = rng.choice(view.hand)
            pending.append((j,inputs(view,c)))
            trick = p.play(j,c)
            if trick:
                for player, features in pending:
                    x.append(features)
                    y.append((trick.points if player == trick.winner else -trick.points)/22)
                pending.clear()
    return np.array(x), np.array(y)[:,None]


def basic(v):
    cards = list(v.hand)
    if v.table:
        winning_cards = [c for c in cards if second_card_wins(v.table[0][1],c,v.trump)]
        if winning_cards: cards = winning_cards
    return min(cards,key=lambda c:c.points*4 + c.strength + 15*(c.suit==v.trump))


def evaluate(red, opponent, start):
    rng=random.Random(start)
    points=[]; wins=draws=0
    for n in range(300):
        p=Game(start+n); network_player=n%2
        while not p.finished:
            v=p.observe(p.turn)
            c=red.choose(v) if p.turn==network_player else (rng.choice(v.hand) if opponent=='random_policy' else basic(v))
            p.play(p.turn,c)
        points.append(p.points[network_player])
        wins+=p.points[network_player]>60
        draws+=p.points[network_player]==60
    return dict(matches=300,wins=wins,draws=draws,mean_points=float(np.mean(points)))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--matches', type=int, default=2500)
    parser.add_argument('--model', default=str(MODEL))
    args=parser.parse_args()
    destination=Path(args.model)
    if destination.exists(): raise SystemExit('A model already exists; it is not overwritten automatically.')
    x,y=examples(1000,args.matches)
    xv,yv=examples(100000,500)
    rng=np.random.default_rng(42)
    parameters=[rng.normal(0,.3,(12,32)),np.zeros(32),rng.normal(0,.2,(32,1)),np.zeros(1)]
    moments=[np.zeros_like(p) for p in parameters]; variances=[p.copy() for p in moments]
    best=float('inf'); best_cards=None; history=[]; t=0
    def predict(data): return np.tanh(data@parameters[0]+parameters[1])@parameters[2]+parameters[3]
    for epoch in range(61):
        if epoch:
            for batch in np.array_split(rng.permutation(len(x)),196):
                xb,yb=x[batch],y[batch]
                w1,b1,w2,b2=parameters
                h=np.tanh(xb@w1+b1); d=2*(h@w2+b2-yb)/len(xb)
                dh=(d@w2.T)*(1-h*h)
                gradients=[xb.T@dh,dh.sum(0),h.T@d,d.sum(0)]
                t+=1
                for i,g in enumerate(gradients):
                    moments[i]=.9*moments[i]+.1*g
                    variances[i]=.999*variances[i]+.001*g*g
                    parameters[i]-=.002*(moments[i]/(1-.9**t))/(np.sqrt(variances[i]/(1-.999**t))+1e-8)
        loss=float(np.mean((predict(xv)-yv)**2))
        history.append(dict(epoch=epoch,validation_mse=loss))
        if loss<best: best=loss; best_cards=[p.copy() for p in parameters]
        if epoch%10==0: print(f'Epoch {epoch}: validation MSE {loss:.5f}',flush=True)
    np.savez(destination,**dict(zip(('w1','b1','w2','b2'),best_cards)))
    report=dict(target='Next-trick net points / 22; does not optimize the full match outcome',
                 training_matches=args.matches,validation_matches=500,examples=len(x),
                 zero_baseline_mse=float(np.mean(yv*yv)),history=history,
                 evaluation={r:evaluate(Network(destination),r,200000+(i*10000)) for i,r in enumerate(['random_policy','basic'])})
    destination.with_suffix('.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report['evaluation'],indent=2),flush=True)


if __name__=='__main__': main()
