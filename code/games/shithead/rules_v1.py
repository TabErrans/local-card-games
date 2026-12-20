"""Two-player Shithead: 2 resets, 10/four matching cards burn; no jokers.

Ace high. Refill to three while stock remains. Then use face-up cards
and finally face-down cards. Setup is fixed, without initial swaps;
seed % 2 starts, alternating seats in simulations.
"""
from itertools import combinations
from engine.shuffle import shuffled
from decks.deck import deck

CARDS = tuple(deck('french') + deck('spanish', include_eights_and_nines=True))


def card_rank(c):
    return 14 if CARDS[c].value == 1 else CARDS[c].value


def card_info(c):
    x=CARDS[c]
    suits={'coins':'coins','cups':'cups','swords':'swords','clubs':'clubs'}
    image=(f'res://assets/french/{x.suit}_{x.value:02}.png' if x.kind=='french' else f'res://assets/spanish/card_{suits[x.suit]}_{x.value:02}.svg')
    return dict(id=c,name=x.name,suit=x.suit,value=x.value,
                image=image)


class Game:
    def __init__(self, seed, kind='french'):
        if kind not in ('french','spanish','spanish48'): raise ValueError('Unknown deck')
        self.kind=kind
        family='french' if kind=='french' else 'spanish'
        self.initial_cards={i for i,c in enumerate(CARDS) if c.kind==family and not (kind=='spanish' and c.value in (8,9))}
        self.seed=int(seed)
        self.stock=shuffled(sorted(self.initial_cards), self.seed)
        self.face_down=[[self.stock.pop() for _ in range(3)] for _ in range(2)]
        self.face_up=[[self.stock.pop() for _ in range(3)] for _ in range(2)]
        self.hands=[[self.stock.pop() for _ in range(3)] for _ in range(2)]
        self.pile=[];self.burned=[];self.turn=self.seed%2
        self.winner=None;self.steps=0;self.message='The match is ready.'

    @property
    def finished(self): return self.winner is not None

    def remaining(self,j):
        return len(self.hands[j])+len(self.face_up[j])+sum(c is not None for c in self.face_down[j])

    def phase(self,j):
        if self.hands[j]: return 'hand'
        if self.face_up[j]: return 'face_up'
        return 'face_down'

    def beats_pile(self,c):
        return not self.pile or card_rank(c) in (2,10) or card_rank(self.pile[-1])==2 or card_rank(c)>=card_rank(self.pile[-1])

    def legal_actions(self):
        if self.finished: return []
        j=self.turn;phase=self.phase(j)
        if phase=='face_down':
            return [dict(kind='blind',index=i) for i,c in enumerate(self.face_down[j]) if c is not None]
        cards=self.hands[j] if phase=='hand' else self.face_up[j]
        groups={}
        for c in cards:
            if self.beats_pile(c): groups.setdefault(card_rank(c),[]).append(c)
        actions=[]
        for group in groups.values():
            for n in range(1,len(group)+1):
                actions.extend(dict(kind='play',cards=list(combo)) for combo in combinations(sorted(group),n))
        if self.pile:
            if phase=='hand': actions.append(dict(kind='pickup'))
            else: actions.extend(dict(kind='pickup',card=c) for c in cards)
        return actions

    def observe(self,j):
        """Only information available to the player; hidden cards are empty slots."""
        return dict(kind=self.kind,player=j,turn=self.turn,hand=tuple(self.hands[j]),
                    face_up=(tuple(self.face_up[0]),tuple(self.face_up[1])),
                    face_down=(tuple(c is not None for c in self.face_down[0]),tuple(c is not None for c in self.face_down[1])),
                    opponent_hand=len(self.hands[1-j]),pile=tuple(self.pile),
                    burned=tuple(self.burned),stock=len(self.stock),phase=self.phase(j),
                    remaining=(self.remaining(0),self.remaining(1)),
                    legal_actions=self.legal_actions() if j==self.turn else [],finished=self.finished,winner=self.winner)

    def play(self,action):
        if self.finished: raise ValueError('The match has finished')
        if action not in self.legal_actions(): raise ValueError('Invalid move for this turn')
        j=self.turn;phase=self.phase(j);name='You' if j==0 else 'The neural player'
        self.steps+=1
        if action['kind']=='pickup':
            if phase=='face_up':
                c=action['card'];self.face_up[j].remove(c);self.pile.append(c)
            n=len(self.pile);self.hands[j].extend(self.pile);self.pile=[]
            self.turn=1-j;self.message=f'{name} picks up {n} cards.'
            return
        if phase=='face_down':
            i=action['index'];c=self.face_down[j][i];self.face_down[j][i]=None
            if not self.beats_pile(c):
                self.hands[j].extend(self.pile+[c]);self.pile=[];self.turn=1-j
                self.message=f'{name} reveals {CARDS[c].name} of {CARDS[c].suit}: cannot beat the pile; picks up.'
                return
            plays=[c]
        else:
            plays=action['cards']
            source=self.hands[j] if phase=='hand' else self.face_up[j]
            for c in plays: source.remove(c)
        self.pile.extend(plays)
        while len(self.hands[j])<3 and self.stock: self.hands[j].append(self.stock.pop())
        burn=card_rank(plays[-1])==10 or (len(self.pile)>=4 and len({card_rank(c) for c in self.pile[-4:]})==1)
        self.message=f"{name} plays {len(plays)} × {CARDS[plays[0]].name}."
        if burn:
            self.burned.extend(self.pile);self.pile=[]
            self.message+=' Burns the pile and plays again.'
        else: self.turn=1-j
        if self.remaining(j)==0:
            self.winner=j;self.message+=' You won!' if j==0 else ' The neural player wins.'

    def check_cards(self):
        all_items=self.stock+self.pile+self.burned+sum(self.hands,[])+sum(self.face_up,[])
        all_items += [c for row in self.face_down for c in row if c is not None]
        assert len(all_items)==len(self.initial_cards) and set(all_items)==self.initial_cards
