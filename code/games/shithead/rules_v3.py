"""Shithead v3: preparación inicial y reglas del siete y del ocho."""
from itertools import combinations
from .rules_v2 import Partida as PreviousGame, CARTAS, ficha, rango

RULES='initial-swap-v3'


class Partida(PreviousGame):
    def __init__(self,semilla,tipo='francesa'):
        super().__init__(semilla,tipo)
        self.turno_inicial=self.turno
        self.preparadas=[False,False]
        self.turno=0
        self.mensaje='Puedes intercambiar cartas de tu mano con tus visibles. Confirma cuando estés listo.'

    @property
    def preparando(self):return not all(self.preparadas)

    def fase(self,j):
        return 'preparacion' if self.preparando else super().fase(j)

    def legales(self):
        if self.preparando:
            cartas=sorted(self.manos[self.turno]+self.visibles[self.turno])
            return [dict(tipo='preparar',visibles=list(c)) for c in combinations(cartas,3)]
        return super().legales()

    def observar(self,j):
        vista=super().observar(j)
        vista.update(preparando=self.preparando,preparadas=tuple(self.preparadas))
        return vista

    def jugar(self,accion):
        if self.preparando:
            if accion not in self.legales():raise ValueError('Elige tres visibles entre tu mano y tus visibles originales')
            j=self.turno
            disponibles=self.manos[j]+self.visibles[j]
            self.visibles[j]=list(accion['visibles'])
            self.manos[j]=[c for c in disponibles if c not in self.visibles[j]]
            self.preparadas[j]=True
            self.pasos+=1
            self.turno=1 if not self.preparadas[1] else self.turno_inicial
            self.mensaje=('Preparación lista. Empieza la partida.' if not self.preparando else 'Tus cartas están preparadas. La red elige sus visibles.')
            return
        return super().jugar(accion)
