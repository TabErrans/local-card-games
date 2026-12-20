"""Play a valid card when possible; forced pickups are automatic."""
from .rules_v6 import Partida as PreviousGame, starting_key, CARTAS, ficha, rango, VARIANTS

RULES='automatic-pickup-v7'


class Partida(PreviousGame):
    def __init__(self,*args,three_mode='transparent',**kwargs):
        if three_mode not in ('transparent','copy_effect'):raise ValueError('Unknown three rule')
        self.three_mode=three_mode
        super().__init__(*args,**kwargs)
        self.automatic_pickups=[]

    def observar(self,j):
        view=super().observar(j)
        view['three_mode']=self.three_mode
        return view

    def legales(self):
        actions=super().legales()
        if any(a['tipo']=='jugar' for a in actions):
            return [a for a in actions if a['tipo']!='recoger']
        return actions

    def jugar(self,action):
        player=self.turno
        previous_rank=self.valor_monton()
        was_preparing=self.preparando
        super().jugar(action)
        if (self.three_mode=='copy_effect' and not was_preparing and not self.terminada
                and action['tipo']!='recoger' and self.monton and rango(self.monton[-1])==3):
            # The physical card stays a three: four-of-a-kind never uses copied ranks.
            self.mensaje=self.mensaje.split(' El tres')[0]
            if previous_rank==8:
                self.turno=player
                self.mensaje+=' El tres copia el ocho: debes jugar otra carta válida.'
            elif previous_rank is not None:
                self.mensaje+=f' El tres copia el valor y efecto del {previous_rank}.'
            else:
                self.mensaje+=' No hay carta anterior que copiar.' 
        if self.terminada or self.preparando or not self.monton:return
        actions=self.legales()
        if not actions or any(a['tipo']!='recoger' for a in actions):return
        player=self.turno
        # When face-up cards cannot be played, collect the lowest one with the pile.
        pickup=min(actions,key=lambda a:(rango(a['carta']),a['carta']) if 'carta' in a else (0,0))
        previous=self.mensaje
        self.automatic_pickups.append(dict(player=player,action=pickup,after_step=self.pasos,pile_size=len(self.monton),
            hand=list(self.manos[player]),faceup=list(self.visibles[player]),pile=list(self.monton),
            phase=self.fase(player),effective_rank=self.valor_monton()))
        super().jugar(pickup)
        self.mensaje=previous+' '+self.mensaje
