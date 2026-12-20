"""Shithead v2: 7 exige menos de 7; 8 exige continuar en el mismo turno.

El 2 y el 10 conservan sus excepciones. El robo hasta tres sigue precediendo
al turno extra. Cuatro iguales queman antes de aplicar el efecto del ocho.
Si la última carta termina el juego, se gana también cuando sea un ocho.
"""
from .rules_v1 import Partida as BasePartida, CARTAS, ficha, rango

RULES='seven-eight-v2'


class Partida(BasePartida):
    def supera(self,c):
        if not self.monton or rango(c) in (2,10) or rango(self.monton[-1])==2:
            return True
        if rango(self.monton[-1])==7:
            return rango(c)<7
        return rango(c)>=rango(self.monton[-1])

    def jugar(self,accion):
        jugador=self.turno
        super().jugar(accion)
        if self.terminada or accion['tipo']=='recoger' or not self.monton:
            return
        if rango(self.monton[-1])==8:
            self.turno=jugador
            self.mensaje+=' El ocho obliga a continuar con 8 o más (o 2/10).'
            if self.fase(jugador)!='ocultas' and not any(a['tipo']=='jugar' for a in self.legales()):
                cantidad=len(self.monton)
                self.manos[jugador].extend(self.monton)
                self.monton=[]
                self.turno=1-jugador
                self.mensaje+=f' No puede continuar: recoge {cantidad} cartas, incluido el ocho.'
        elif rango(self.monton[-1])==7:
            self.mensaje+=' Ahora hay que jugar menos de 7 (o un 10).'
