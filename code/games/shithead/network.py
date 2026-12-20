"""Action values from public information: NumPy network 52 → 32 → 1."""
from pathlib import Path
import random
import numpy as np
from .rules import card_rank

BASE=Path(__file__).parent
BASE_MODEL=BASE/'models'/'initial_v6.npz'
FEATURE_COUNT=52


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
    if v.get('variant')=="auto_four" and r!=10:
        owners=list(v.get('pile_owners',()))+[j]*len(cs)
        burns=burns and len(set(owners[-4:]))>1
    # Copied effects use the existing action-rank features; burning was computed
    # above exclusively from printed ranks. Transparent mode is unchanged.
    if r==3 and v.get('three_mode')=='copy_effect':
        r=v.get('effective_rank') or r
    base=np.array([
        len(v['hand'])/52,v['opponent_hand']/52,len(v['face_up'][j])/3,len(v['face_up'][opponent])/3,
        sum(v['face_down'][j])/3,sum(v['face_down'][opponent])/3,v['stock']/34,len(pile)/52,
        (v.get('effective_rank') or 0)/14 if 'effective_rank' in v else card_rank(pile[-1])/14 if pile else 0,min(repeated,4)/4,
        float(v['phase']=='hand'),float(v['phase']=='face_up'),float(v['phase']=='face_down'),
        float(kind=='pickup'),float(kind=='blind'),r/14,len(cs)/4,float(r==2),float(r==10),float(burns),
        sum(card_rank(c) in (2,3,10) for c in v['hand'])/4,
        sum(card_rank(c) for c in v['hand'])/(14*max(1,len(v['hand']))),
        v['remaining'][j]/52,v['remaining'][opponent]/52,
    ],dtype=np.float32)
    # During setup, evaluate the final distribution between hand and table.
    extra=np.zeros(27,dtype=np.float32)
    if kind=='setup':
        extra[0]=1
        chosen_cards=set(a['face_up'])
        combined=list(v['hand'])+list(v['face_up'][j])
        for c in combined:
            index=(1 if c in chosen_cards else 14)+(1 if card_rank(c)==14 else card_rank(c))-1
            extra[index]+=1/3
    return np.concatenate([base,extra,np.array([float(v.get('variant')=="auto_four")],dtype=np.float32)])


def basic(v):
    actions=v['legal_actions']
    if v.get('preparing'):
        available=list(v['hand'])+list(v['face_up'][v['player']])
        best_cards=sorted(available,key=lambda c:(card_rank(c) in (2,3,10),card_rank(c)),reverse=True)[:3]
        return dict(kind='setup',face_up=sorted(best_cards))
    plays=[a for a in actions if a['kind']=='play']
    if plays:
        return min(plays,key=lambda a: (card_rank(a['cards'][0]) in (2,3,10),card_rank(a['cards'][0])-3*len(a['cards']),-len(a['cards'])))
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


def load_policy(path):
    """Load preserved 52-input models or inventory-aware 78-input models."""
    model=Network(path)
    width=model.parameters[0].shape[0]
    if width==52:return model
    if width==78:
        from .network_inventory import Network as InventoryNetwork
        policy=InventoryNetwork.__new__(InventoryNetwork)
        policy.parameters=model.parameters
        return policy
    raise ValueError(f'Unsupported policy input count: {width}')
