"""Experimental 78-input policy. Only own known playable cards, never hidden identities."""
import numpy as np
from .network import Network as BaseNetwork,inputs as base_inputs
from .rules import card_rank

FEATURE_COUNT=78

def histogram(cards):
    result=np.zeros(13,dtype=np.float32)
    for c in cards:result[card_rank(c)-2]+=0.25
    return result

def inputs(view,action):
    j=view['player']
    # Face-up cards replace hand as the source only when the hand is empty.
    source=list(view['face_up'][j] if view['phase']=='face_up' else view['hand'])
    retained=list(source)
    if action['kind']=='setup':
        chosen=set(action['face_up'])
        retained=[c for c in list(view['hand'])+list(view['face_up'][j]) if c not in chosen]
    elif action['kind']=='play':
        for c in action['cards']:retained.remove(c)
    elif action['kind']=='pickup':
        retained=list(view['hand'])+list(view['pile'])
        if 'card' in action:retained.append(action['card'])
    # Before unknown draws, reveals, and automatic four removal; not a full future-state prediction.
    return np.concatenate([base_inputs(view,action),histogram(source),histogram(retained)])

class Network(BaseNetwork):
    def choose(self,view):
        actions=[a for a in view['legal_actions'] if a['kind']!='pickup'] or view['legal_actions']
        x=np.stack([inputs(view,a) for a in actions])
        return actions[int(np.argmax(self.values(x)))]
