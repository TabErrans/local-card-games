"""Seven accepts seven or below; 2, 3 and 10 remain wildcards."""
from .rules_v5 import Game as PreviousGame, starting_key, CARDS, card_info, card_rank, VARIANTS

RULES='seven-inclusive-v6'


class Game(PreviousGame):
    def beats_pile(self,c):
        previous=self.pile_rank()
        if previous in (None,2) or card_rank(c) in (2,3,10):return True
        if previous==7:return card_rank(c)<=7
        return card_rank(c)>=previous

    def play(self,action):
        super().play(action)
        self.message=self.message.replace('less than 7 (or a 10)', '7 o menos (o 2/3/10)').replace('less than 7 (or 2/3/10)', '7 o menos (o 2/3/10)')
