"""Action values from public information: NumPy network 24 → 32 → 1."""
from pathlib import Path
import random
import numpy as np
from .rules import card_rank

BASE=Path(__file__).parent
BASE_MODEL=BASE/'models'/'initial_v2.npz'


def inputs(v,a):
    j=v['player'];opponent=1-j;pile=v['pile']
    kind=a['kind'];cs=a.get('cards',[])
    r=card_rank(cs[0]) if cs else 0
    repeated=0
    if pile:
        for c in reversed(pile):
            if card_rank(c)!=card_rank(pile[-1]): break
            repeated+=1
    burns=bool(cs and (r==10 or (pile and r==card_rank(pile[-1]) and repeated+len(cs)>=4) or len(cs)==4))
    return np.array([
        len(v['hand'])/52,v['opponent_hand']/52,len(v['face_up'][j])/3,len(v['face_up'][opponent])/3,
        sum(v['face_down'][j])/3,sum(v['face_down'][opponent])/3,v['stock']/34,len(pile)/52,
        card_rank(pile[-1])/14 if pile else 0,min(repeated,4)/4,
        float(v['phase']=='hand'),float(v['phase']=='face_up'),float(v['phase']=='face_down'),
        float(kind=='pickup'),float(kind=='blind'),r/14,len(cs)/4,float(r==2),float(r==10),float(burns),
        sum(card_rank(c) in (2,10) for c in v['hand'])/4,
        sum(card_rank(c) for c in v['hand'])/(14*max(1,len(v['hand']))),
        v['remaining'][j]/52,v['remaining'][opponent]/52,
    ],dtype=np.float32)


def basic(v):
    actions=v['legal_actions']
    plays=[a for a in actions if a['kind']=='play']
    if plays:
        return min(plays,key=lambda a: (card_rank(a['cards'][0]) in (2,10),card_rank(a['cards'][0])-3*len(a['cards']),-len(a['cards'])))
    return actions[0]


def random_policy(v,rng):
    plays=[a for a in v['legal_actions'] if a['kind']!='pickup']
    return rng.choice(plays or v['legal_actions'])


class Network:
    def __init__(self,path=BASE_MODEL):
        with np.load(path,allow_pickle=False) as m:
            self.parameters=[m[k].copy() for k in ('w1','b1','w2','b2')]

    def values(self,x):
        w1,b1,w2,b2=self.parameters
        return np.tanh(x@w1+b1)@w2+b2

    def choose(self,v):
        # Do not voluntarily pick up when a play exists, matching simulated data.
        actions=[a for a in v['legal_actions'] if a['kind']!='pickup'] or v['legal_actions']
        x=np.stack([inputs(v,a) for a in actions])
        return actions[int(np.argmax(self.values(x)))]
