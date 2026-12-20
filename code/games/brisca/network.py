"""Red neuronal pequeña: predice puntos netos de la próxima baza por carta."""
from pathlib import Path
import numpy as np
from .rules import gana_segunda

MODELO = Path(__file__).parent / 'modelo_brisca.npz'


def entradas(vista, carta):
    salida = vista.mesa[0][1] if vista.mesa else None
    return np.array([
        carta.puntos / 11, carta.fuerza / 10, float(carta.palo == vista.triunfo),
        float(salida is not None), salida.puntos / 11 if salida else 0,
        salida.fuerza / 10 if salida else 0,
        float(salida.palo == vista.triunfo) if salida else 0,
        float(salida.palo == carta.palo) if salida else 0,
        float(gana_segunda(salida, carta, vista.triunfo)) if salida else 0,
        vista.cartas_por_robar / 34,
        sum(c.puntos for c in vista.mano) / 33,
        sum(c.palo == vista.triunfo for c in vista.mano) / 3,
    ], dtype=np.float64)


class Red:
    def __init__(self, ruta=MODELO):
        with np.load(ruta, allow_pickle=False) as m:
            self.w1, self.b1, self.w2, self.b2 = [m[k].copy() for k in ('w1','b1','w2','b2')]

    def elegir(self, vista):
        x = np.stack([entradas(vista,c) for c in vista.mano])
        valores = np.tanh(x @ self.w1 + self.b1) @ self.w2 + self.b2
        return vista.mano[int(np.argmax(valores))]
