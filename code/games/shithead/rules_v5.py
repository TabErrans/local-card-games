"""Optional automatic four-of-a-kind removal; historical rules stay replayable."""
from collections import Counter
from .rules_v4 import Game as PreviousGame, starting_key, CARDS, card_info, card_rank

RULES='four-in-hand-v5'
VARIANTS=('classic','auto_four')


class Game(PreviousGame):
    def __init__(self,seed,kind='french',variant='classic'):
        if variant not in VARIANTS:raise ValueError('Unknown variant')
        self.variant=variant
        self.pile_owners=[]
        self.discards=[]
        super().__init__(seed,kind)

    def observe(self,j):
        view=super().observe(j)
        view.update(variant=self.variant,pile_owners=tuple(self.pile_owners))
        return view

    def remove_four_of_a_kind(self,j):
        """Automatic: no turn consumed and no change to the table pile."""
        while True:
            ranks=[r for r,n in Counter(card_rank(c) for c in self.hands[j]).items() if n==4]
            if not ranks:return
            for r in ranks:
                cards=[c for c in self.hands[j] if card_rank(c)==r]
                self.hands[j]=[c for c in self.hands[j] if card_rank(c)!=r]
                self.burned.extend(cards)
                self.discards.append(dict(player=j,value=r,cards=cards,step=self.steps))
                self.message+=f' {"You remove" if j==0 else "The neural player removes"} four {CARDS[cards[0]].name} from the hand; removed from play without clearing the pile.'
            self.draw_cards(j)

    def draw_cards(self,j):
        while len(self.hands[j])<3 and self.stock:self.hands[j].append(self.stock.pop())

    def finalize(self,j):
        self.remove_four_of_a_kind(j)
        if self.remaining(j)==0:
            self.winner=j
            self.message+=' You won!' if j==0 else ' The neural player wins.'

    def play(self,action):
        if self.variant=='classic' or self.preparing:
            return super().play(action)
        if self.finished:raise ValueError('The match has finished')
        if action not in self.legal_actions():raise ValueError('Invalid move for this turn')
        j=self.turn;phase=self.phase(j);name='You' if j==0 else 'The neural player'
        self.steps+=1
        if action['kind']=='pickup':
            if phase=='face_up':
                c=action['card'];self.face_up[j].remove(c);self.pile.append(c)
            n=len(self.pile)
            self.hands[j].extend(self.pile);self.pile=[];self.pile_owners=[]
            self.turn=1-j;self.message=f'{name} picks up {n} cards.'
            self.finalize(j)
            return
        if phase=='face_down':
            i=action['index'];c=self.face_down[j][i];self.face_down[j][i]=None
            if not self.beats_pile(c):
                self.hands[j].extend(self.pile+[c]);self.pile=[];self.pile_owners=[]
                self.turn=1-j;self.message=f'{name} reveals a card that cannot beat the pile; picks up.'
                self.finalize(j)
                return
            cards=[c]
        else:
            cards=action['cards']
            origin=self.hands[j] if phase=='hand' else self.face_up[j]
            for c in cards:origin.remove(c)
        self.pile.extend(cards);self.pile_owners.extend([j]*len(cards))
        self.draw_cards(j)
        rank=card_rank(cards[-1])
        four=(len(self.pile)>=4 and len({card_rank(c) for c in self.pile[-4:]})==1
              and len(set(self.pile_owners[-4:]))>1)
        self.message=f'{name} plays {len(cards)} × {CARDS[cards[0]].name}.'
        if rank==10 or four:
            self.burned.extend(self.pile);self.pile=[];self.pile_owners=[]
            self.message+=' Clears the pile and plays again.'
        else:self.turn=1-j
        self.finalize(j)
        if self.finished or not self.pile:return
        if rank==8:
            self.turn=j
            self.message+=' The eight requires another 8 or higher (or 2/3/10).'
            if self.phase(j)!='face_down' and not any(a['kind']=='play' for a in self.legal_actions()):
                self.hands[j].extend(self.pile);self.pile=[];self.pile_owners=[]
                self.turn=1-j;self.message+=' Cannot continue: picks up.'
                self.finalize(j)
        elif rank==7:self.message+=' Now play less than 7 (or 2/3/10).'
        elif rank==3:self.message+=' The three retains the previous value without repeating effects.'
