"""Isolated strategy experiment; game rules and learned weights are unchanged."""
import numpy as np
from .network_inventory import Red as InventoryNetwork,entradas
from .rules import rango


def candidates(view):
    legal=[a for a in view['legales'] if a['tipo']!='recoger'] or view['legales']
    hand_ranks={rango(c) for c in view['mano']}
    if view.get('effective_rank')!=5 or {2,10}.issubset(hand_ranks):return legal
    without_threes=[a for a in legal if not (a['tipo']=='jugar' and rango(a['cartas'][0])==3)]
    return without_threes or legal


class Red(InventoryNetwork):
    def __init__(self,path):
        super().__init__(path)
        self.changed=0

    def elegir(self,view):
        legal=[a for a in view['legales'] if a['tipo']!='recoger'] or view['legales']
        scores=self.valores(np.stack([entradas(view,a) for a in legal])).reshape(-1)
        original=int(np.argmax(scores))
        permitted=candidates(view)
        selected=max((i for i,a in enumerate(legal) if a in permitted),key=lambda i:float(scores[i]))
        self.changed+=selected!=original
        return legal[selected]
