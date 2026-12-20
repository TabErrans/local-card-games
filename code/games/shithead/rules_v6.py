"""Seven accepts seven or below; 2, 3 and 10 remain wildcards."""
from .rules_v5 import Partida as PreviousGame, starting_key, CARTAS, ficha, rango, VARIANTS

RULES='seven-inclusive-v6'


class Partida(PreviousGame):
    def supera(self,c):
        previous=self.valor_monton()
        if previous in (None,2) or rango(c) in (2,3,10):return True
        if previous==7:return rango(c)<=7
        return rango(c)>=previous

    def jugar(self,accion):
        super().jugar(accion)
        self.mensaje=self.mensaje.replace('menos de 7 (o un 10)', '7 o menos (o 2/3/10)').replace('menos de 7 (o 2/3/10)', '7 o menos (o 2/3/10)')
