"""Play a valid card when possible; forced pickups are automatic."""
from .rules_v6 import Game as PreviousGame, starting_key, CARDS, card_info, card_rank, VARIANTS

RULES='blocked-faceup-v8'


class Game(PreviousGame):
    def __init__(self,*args,three_mode='transparent',**kwargs):
        if three_mode not in ('transparent','copy_effect'):raise ValueError('Unknown three rule')
        self.three_mode=three_mode
        super().__init__(*args,**kwargs)
        self.automatic_pickups=[]
        self.blocked=False
        self._position_counts={}

    def observe(self,j):
        view=super().observe(j)
        view['three_mode']=self.three_mode
        view.update(blocked=self.blocked,repetitions=self.repetitions,can_claim_block=self.can_claim_block)
        return view

    def legal_actions(self):
        actions=super().legal_actions()
        if any(a['kind']=='play' for a in actions):
            return [a for a in actions if a['kind']!='pickup']
        if actions and all(a['kind']=='pickup' for a in actions):
            return [dict(kind='pickup')]
        return actions

    def collect_pile(self,action):
        if self.phase(self.turn)!='face_up':
            return super().play(action)
        if action not in self.legal_actions():raise ValueError('Invalid move for this turn')
        player=self.turn
        count=len(self.pile)
        self.steps+=1
        self.hands[player].extend(self.pile)
        self.pile=[]
        self.pile_owners=[]
        self.turn=1-player
        self.message=f'{"You" if player==0 else "The neural player"} picks up {count} cards.'
        if self.variant=='auto_four':self.finalize(player)

    @property
    def finished(self):
        return self.winner is not None or getattr(self,'blocked',False)

    def position_key(self):
        return (self.turn,tuple(self.prepared),tuple(map(tuple,self.hands)),
                tuple(map(tuple,self.face_up)),tuple(map(tuple,self.face_down)),
                tuple(self.stock),tuple(self.pile),tuple(self.burned),tuple(self.pile_owners))

    @property
    def repetitions(self):
        return self._position_counts.get(self.position_key(),0) if not self.preparing else 0

    @property
    def can_claim_block(self):
        return not self.finished and self.repetitions>=3

    def _record_position(self):
        if not self.preparing and not self.finished:
            key=self.position_key()
            self._position_counts[key]=self._position_counts.get(key,0)+1

    def play(self,action):
        if action['kind']=='blocked':
            if not self.can_claim_block:raise ValueError('The same position must occur three times to claim a draw')
            self.blocked=True
            self.steps+=1
            self.message='Draw by repetition: the same position occurred three times. No winner.'
            return
        initial_key=self.position_key() if not self._position_counts and not self.preparing else None
        self._play_normal(action)
        if initial_key is not None:self._position_counts[initial_key]=1
        self._record_position()

    def _play_normal(self,action):
        player=self.turn
        previous_rank=self.pile_rank()
        was_preparing=self.preparing
        if action['kind']=='pickup':self.collect_pile(action)
        else:super().play(action)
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
        # Blocked face-up cards stay on the table; collect only the pile.
        pickup=min(actions,key=lambda a:(card_rank(a['card']),a['card']) if 'card' in a else (0,0))
        previous=self.message
        self.automatic_pickups.append(dict(player=player,action=pickup,after_step=self.steps,pile_size=len(self.pile),
            hand=list(self.hands[player]),faceup=list(self.face_up[player]),pile=list(self.pile),
            phase=self.phase(player),effective_rank=self.pile_rank()))
        self.collect_pile(pickup)
        self.message=previous+' '+self.message
