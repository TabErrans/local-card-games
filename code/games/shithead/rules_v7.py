"""Play a valid card when possible; forced pickups are automatic."""
from .rules_v6 import Game as PreviousGame, starting_key, CARDS, card_info, card_rank, VARIANTS

RULES='automatic-pickup-v7'


class Game(PreviousGame):
    def __init__(self,*args,three_mode='transparent',**kwargs):
        if three_mode not in ('transparent','copy_effect'):raise ValueError('Unknown three rule')
        self.three_mode=three_mode
        super().__init__(*args,**kwargs)
        self.automatic_pickups=[]

    def observe(self,j):
        view=super().observe(j)
        view['three_mode']=self.three_mode
        return view

    def legal_actions(self):
        actions=super().legal_actions()
        if any(a['kind']=='play' for a in actions):
            return [a for a in actions if a['kind']!='pickup']
        return actions

    def play(self,action):
        player=self.turn
        previous_rank=self.pile_rank()
        was_preparing=self.preparing
        super().play(action)
        if (self.three_mode=='copy_effect' and not was_preparing and not self.finished
                and action['kind']!='pickup' and self.pile and card_rank(self.pile[-1])==3):
            # The physical card stays a three: four-of-a-kind never uses copied ranks.
            self.message=self.message.split(' The three')[0]
            if previous_rank==8:
                self.turn=player
                self.message+=' The three copies the eight: play another valid card.'
            elif previous_rank is not None:
                self.message+=f' The three copies the value and effect of {previous_rank}.'
            else:
                self.message+=' There is no previous card to copy.'
        if self.finished or self.preparing or not self.pile:return
        actions=self.legal_actions()
        if not actions or any(a['kind']!='pickup' for a in actions):return
        player=self.turn
        # When face-up cards cannot be played, collect the lowest one with the pile.
        pickup=min(actions,key=lambda a:(card_rank(a['card']),a['card']) if 'card' in a else (0,0))
        previous=self.message
        self.automatic_pickups.append(dict(player=player,action=pickup,after_step=self.steps,pile_size=len(self.pile),
            hand=list(self.hands[player]),faceup=list(self.face_up[player]),pile=list(self.pile),
            phase=self.phase(player),effective_rank=self.pile_rank()))
        super().play(pickup)
        self.message=previous+' '+self.message
