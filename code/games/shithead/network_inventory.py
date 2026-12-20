"""Experimental 78-input policy. Only own known playable cards, never hidden identities."""
import numpy as np
from .network import Red as BaseNetwork,entradas as base_inputs
from .rules import rango

FEATURE_COUNT=78

def histogram(cards):
    result=np.zeros(13,dtype=np.float32)
    for c in cards:result[rango(c)-2]+=0.25
    return result

def entradas(view,action):
    j=view['jugador']
    # Face-up cards replace hand as the source only when the hand is empty.
    source=list(view['visibles'][j] if view['fase']=='visibles' else view['mano'])
    retained=list(source)
    if action['tipo']=='preparar':
        chosen=set(action['visibles'])
        retained=[c for c in list(view['mano'])+list(view['visibles'][j]) if c not in chosen]
    elif action['tipo']=='jugar':
        for c in action['cartas']:retained.remove(c)
    elif action['tipo']=='recoger':
        retained=list(view['mano'])+list(view['monton'])
        if 'carta' in action:retained.append(action['carta'])
    # Before unknown draws, reveals, and automatic four removal; not a full future-state prediction.
    return np.concatenate([base_inputs(view,action),histogram(source),histogram(retained)])

class Red(BaseNetwork):
    def elegir(self,view):
        actions=[a for a in view['legales'] if a['tipo']!='recoger'] or view['legales']
        x=np.stack([entradas(view,a) for a in actions])
        return actions[int(np.argmax(self.valores(x)))]
