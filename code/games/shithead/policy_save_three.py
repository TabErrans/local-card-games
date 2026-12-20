"""Isolated strategy experiment; game rules and learned weights are unchanged."""
import numpy as np
from .network_inventory import Network as InventoryNetwork,inputs
from .rules import card_rank


def candidates(view):
    legal=[a for a in view['legal_actions'] if a['kind']!='pickup'] or view['legal_actions']
    hand_ranks={card_rank(c) for c in view['hand']}
    if view.get('effective_rank')!=5 or {2,10}.issubset(hand_ranks):return legal
    without_threes=[a for a in legal if not (a['kind']=='play' and card_rank(a['cards'][0])==3)]
    return without_threes or legal


class Network(InventoryNetwork):
    def __init__(self,path):
        super().__init__(path)
        self.changed=0

    def choose(self,view):
        legal=[a for a in view['legal_actions'] if a['kind']!='pickup'] or view['legal_actions']
        scores=self.values(np.stack([inputs(view,a) for a in legal])).reshape(-1)
        original=int(np.argmax(scores))
        permitted=candidates(view)
        selected=max((i for i,a in enumerate(legal) if a in permitted),key=lambda i:float(scores[i]))
        self.changed+=selected!=original
        return legal[selected]
