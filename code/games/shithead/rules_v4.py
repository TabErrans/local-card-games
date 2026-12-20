"""Shithead v4: transparent three; lowest combination starts after setup."""
import random
from .rules_v3 import Game as PreviousGame, CARDS, card_info, card_rank

RULES='transparent-start-v4'


def starting_key(hand):
    # 4..Ace first; 2 and 3 do not count as the lowest opening cards.
    return tuple(sorted(15 if card_rank(c)==2 else 16 if card_rank(c)==3 else card_rank(c) for c in hand))


class Game(PreviousGame):
    def __init__(self,seed,kind='french'):
        super().__init__(seed,kind)
        self.start_info=dict(winner=None,reason='Pending: both players must confirm their swaps.')

    def pile_rank(self):
        for c in reversed(self.pile):
            if card_rank(c)!=3:return card_rank(c)
        return None

    def beats_pile(self,c):
        previous=self.pile_rank()
        if previous in (None,2) or card_rank(c) in (2,3,10):return True
        if previous==7:return card_rank(c)<7
        return card_rank(c)>=previous

    def observe(self,j):
        view=super().observe(j)
        view['effective_rank']=self.pile_rank()
        return view

    def play(self,action):
        preparing=self.preparing
        super().play(action)
        if preparing:
            if not self.preparing:
                keys=[starting_key(hand) for hand in self.hands]
                tie=keys[0]==keys[1]
                winner=random.Random(self.seed).randrange(2) if tie else (0 if keys[0]<keys[1] else 1)
                self.turn=self.starting_turn=winner
                name='You' if winner==0 else 'The neural player'
                detail='Combinations have equal values: break the tie with a reproducible draw.' if tie else 'The sorted hand is lower when compared left to right, with 2 and 3 last.'
                self.start_info=dict(winner=winner,keys=keys,tie=tie,
                                    reason=f'Starting player: {name}. {detail} May open with any legal card or group, not necessarily the lowest.')
                self.message=f'Setup complete. Starting player: {name}'+(' after a tie-break.' if tie else ' with the lowest combination.')
            return
        if not self.finished and self.pile and card_rank(self.pile[-1])==3:
            value=self.pile_rank()
            self.message+=' The three is transparent: '+('any value may be played.' if value is None else f'retains value {value}, without repeating its effect.')
