"""Play a valid card when possible; forced pickups are automatic."""
from .rules_v6 import Partida as PreviousGame, starting_key, CARTAS, ficha, rango, VARIANTS

RULES='blocked-faceup-v8'


class Partida(PreviousGame):
    def __init__(self,*args,three_mode='transparent',**kwargs):
        if three_mode not in ('transparent','copy_effect'):raise ValueError('Unknown three rule')
        self.three_mode=three_mode
        super().__init__(*args,**kwargs)
        self.automatic_pickups=[]
        self.bloqueada=False
        self._position_counts={}

    def observar(self,j):
        view=super().observar(j)
        view['three_mode']=self.three_mode
        view.update(bloqueada=self.bloqueada,repetitions=self.repetitions,can_claim_block=self.can_claim_block)
        return view

    def legales(self):
        actions=super().legales()
        if any(a['tipo']=='jugar' for a in actions):
            return [a for a in actions if a['tipo']!='recoger']
        if actions and all(a['tipo']=='recoger' for a in actions):
            return [dict(tipo='recoger')]
        return actions

    def collect_pile(self,action):
        if self.fase(self.turno)!='visibles':
            return super().jugar(action)
        if action not in self.legales():raise ValueError('Jugada no válida en este turno')
        player=self.turno
        count=len(self.monton)
        self.pasos+=1
        self.manos[player].extend(self.monton)
        self.monton=[]
        self.monton_jugadores=[]
        self.turno=1-player
        self.mensaje=f'{"Tú" if player==0 else "La red"} recoge {count} cartas.'
        if self.variante=='auto_four':self.finalizar(player)

    @property
    def terminada(self):
        return self.ganador is not None or getattr(self,'bloqueada',False)

    def position_key(self):
        return (self.turno,tuple(self.preparadas),tuple(map(tuple,self.manos)),
                tuple(map(tuple,self.visibles)),tuple(map(tuple,self.ocultas)),
                tuple(self.mazo),tuple(self.monton),tuple(self.quemadas),tuple(self.monton_jugadores))

    @property
    def repetitions(self):
        return self._position_counts.get(self.position_key(),0) if not self.preparando else 0

    @property
    def can_claim_block(self):
        return not self.terminada and self.repetitions>=3

    def _record_position(self):
        if not self.preparando and not self.terminada:
            key=self.position_key()
            self._position_counts[key]=self._position_counts.get(key,0)+1

    def jugar(self,action):
        if action['tipo']=='bloqueo':
            if not self.can_claim_block:raise ValueError('La misma posición debe aparecer tres veces para declarar bloqueo')
            self.bloqueada=True
            self.pasos+=1
            self.mensaje='Tablas por bloqueo: la misma posición se ha repetido tres veces. Nadie gana.'
            return
        initial_key=self.position_key() if not self._position_counts and not self.preparando else None
        self._jugar_normal(action)
        if initial_key is not None:self._position_counts[initial_key]=1
        self._record_position()

    def _jugar_normal(self,action):
        player=self.turno
        previous_rank=self.valor_monton()
        was_preparing=self.preparando
        if action['tipo']=='recoger':self.collect_pile(action)
        else:super().jugar(action)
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
        # Blocked face-up cards stay on the table; collect only the pile.
        pickup=min(actions,key=lambda a:(rango(a['carta']),a['carta']) if 'carta' in a else (0,0))
        previous=self.mensaje
        self.automatic_pickups.append(dict(player=player,action=pickup,after_step=self.pasos,pile_size=len(self.monton),
            hand=list(self.manos[player]),faceup=list(self.visibles[player]),pile=list(self.monton),
            phase=self.fase(player),effective_rank=self.valor_monton()))
        self.collect_pile(pickup)
        self.mensaje=previous+' '+self.mensaje
