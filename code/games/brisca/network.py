"""Small neural network predicting next-trick net points for each card."""
from pathlib import Path
import numpy as np
from .rules import second_card_wins

MODEL = Path(__file__).parent / 'modelo_brisca.npz'


def inputs(view, card):
    lead = view.table[0][1] if view.table else None
    return np.array([
        card.points / 11, card.strength / 10, float(card.suit == view.trump),
        float(lead is not None), lead.points / 11 if lead else 0,
        lead.strength / 10 if lead else 0,
        float(lead.suit == view.trump) if lead else 0,
        float(lead.suit == card.suit) if lead else 0,
        float(second_card_wins(lead, card, view.trump)) if lead else 0,
        view.cards_to_draw / 34,
        sum(c.points for c in view.hand) / 33,
        sum(c.suit == view.trump for c in view.hand) / 3,
    ], dtype=np.float64)


class Network:
    def __init__(self, path=MODEL):
        with np.load(path, allow_pickle=False) as m:
            self.w1, self.b1, self.w2, self.b2 = [m[k].copy() for k in ('w1','b1','w2','b2')]

    def choose(self, view):
        x = np.stack([inputs(view,c) for c in view.hand])
        values = np.tanh(x @ self.w1 + self.b1) @ self.w2 + self.b2
        return view.hand[int(np.argmax(values))]
