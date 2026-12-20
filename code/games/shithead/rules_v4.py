"""Shithead v4: tres transparente y salida por combinación menor tras preparar."""
import random
from .rules_v3 import Partida as PreviousGame, CARTAS, ficha, rango

RULES='transparent-start-v4'


def starting_key(hand):
    # 4..As primero; 2 y 3 no cuentan como las cartas más bajas para salir.
    return tuple(sorted(15 if rango(c)==2 else 16 if rango(c)==3 else rango(c) for c in hand))


class Partida(PreviousGame):
    def __init__(self,semilla,tipo='francesa'):
        super().__init__(semilla,tipo)
        self.start_info=dict(winner=None,reason='Pendiente: ambos jugadores deben confirmar sus intercambios.')

    def valor_monton(self):
        for c in reversed(self.monton):
            if rango(c)!=3:return rango(c)
        return None

    def supera(self,c):
        anterior=self.valor_monton()
        if anterior in (None,2) or rango(c) in (2,3,10):return True
        if anterior==7:return rango(c)<7
        return rango(c)>=anterior

    def observar(self,j):
        vista=super().observar(j)
        vista['effective_rank']=self.valor_monton()
        return vista

    def jugar(self,accion):
        preparando=self.preparando
        super().jugar(accion)
        if preparando:
            if not self.preparando:
                claves=[starting_key(mano) for mano in self.manos]
                empate=claves[0]==claves[1]
                ganador=random.Random(self.semilla).randrange(2) if empate else (0 if claves[0]<claves[1] else 1)
                self.turno=self.turno_inicial=ganador
                nombre='Tú' if ganador==0 else 'La red'
                detalle='Las combinaciones tienen los mismos valores: desempate por sorteo reproducible.' if empate else 'Su mano ordenada es menor al comparar de izquierda a derecha, con 2 y 3 al final.'
                self.start_info=dict(winner=ganador,keys=claves,tie=empate,
                                    reason=f'Empieza {nombre}. {detalle} Puede abrir con cualquier carta o grupo legal, no necesariamente con la menor.')
                self.mensaje=f'Preparación lista. Empieza {nombre}'+(' por desempate.' if empate else ' por tener la combinación más baja.')
            return
        if not self.terminada and self.monton and rango(self.monton[-1])==3:
            valor=self.valor_monton()
            self.mensaje+=' El tres es transparente: '+('se puede jugar cualquier valor.' if valor is None else f'sigue el valor {valor}, sin repetir su efecto.')
