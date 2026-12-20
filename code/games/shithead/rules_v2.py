"""Shithead v2: 7 requires less than 7; 8 requires continuing the same turn.

2 and 10 retain their exceptions. Refill to three still precedes
the extra turn. Four matching cards burn before applying the eight's effect.
A final card wins the game even when it is an eight.
"""
from .rules_v1 import Game as BaseGame, CARDS, card_info, card_rank

RULES='seven-eight-v2'


class Game(BaseGame):
    def beats_pile(self,c):
        if not self.pile or card_rank(c) in (2,10) or card_rank(self.pile[-1])==2:
            return True
        if card_rank(self.pile[-1])==7:
            return card_rank(c)<7
        return card_rank(c)>=card_rank(self.pile[-1])

    def play(self,action):
        player=self.turn
        super().play(action)
        if self.finished or action['kind']=='pickup' or not self.pile:
            return
        if card_rank(self.pile[-1])==8:
            self.turn=player
            self.message+=' The eight requires another 8 or higher (or 2/10).'
            if self.phase(player)!='face_down' and not any(a['kind']=='play' for a in self.legal_actions()):
                count=len(self.pile)
                self.hands[player].extend(self.pile)
                self.pile=[]
                self.turn=1-player
                self.message+=f' Cannot continue: picks up {count} cards, including the eight.'
        elif card_rank(self.pile[-1])==7:
            self.message+=' Now play less than 7 (or a 10).'
