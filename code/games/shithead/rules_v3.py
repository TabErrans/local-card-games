"""Shithead v3: initial setup and seven/eight rules."""
from itertools import combinations
from .rules_v2 import Game as PreviousGame, CARDS, card_info, card_rank

RULES='initial-swap-v3'


class Game(PreviousGame):
    def __init__(self,seed,kind='french'):
        super().__init__(seed,kind)
        self.starting_turn=self.turn
        self.prepared=[False,False]
        self.turn=0
        self.message='Swap hand and face-up cards. Confirm when ready.'

    @property
    def preparing(self):return not all(self.prepared)

    def phase(self,j):
        return 'preparation' if self.preparing else super().phase(j)

    def legal_actions(self):
        if self.preparing:
            cards=sorted(self.hands[self.turn]+self.face_up[self.turn])
            return [dict(kind='setup',face_up=list(c)) for c in combinations(cards,3)]
        return super().legal_actions()

    def observe(self,j):
        view=super().observe(j)
        view.update(preparing=self.preparing,prepared=tuple(self.prepared))
        return view

    def play(self,action):
        if self.preparing:
            if action not in self.legal_actions():raise ValueError('Choose three face-up cards from your original hand and face-up cards')
            j=self.turn
            available=self.hands[j]+self.face_up[j]
            self.face_up[j]=list(action['face_up'])
            self.hands[j]=[c for c in available if c not in self.face_up[j]]
            self.prepared[j]=True
            self.steps+=1
            self.turn=1 if not self.prepared[1] else self.starting_turn
            self.message=('Setup complete. The match begins.' if not self.preparing else 'Your cards are ready. The network chooses its face-up cards.')
            return
        return super().play(action)
