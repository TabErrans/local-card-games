"""Cartas reutilizables: sin puntos ni fuerza, que dependen de cada juego."""
from dataclasses import dataclass
import random


@dataclass(frozen=True)
class Carta:
    tipo: str
    palo: str
    valor: int
    nombre: str


def baraja(tipo: str = "espanola", *, incluir_ochos_y_nueves: bool = False,
           mezclar: bool = False, semilla: int | None = None) -> list[Carta]:
    """Devuelve una baraja NUEVA, ordenada por defecto y sin comodines.

    Española: 40 cartas, o 48 con incluir_ochos_y_nueves=True.
    Francesa: 52 cartas. La semilla solo se usa si mezclar=True.
    """
    tipo = tipo.strip().lower().replace("ñ", "n")
    if tipo == "espanola":
        palos = ("oros", "copas", "espadas", "bastos")
        valores = range(1, 13) if incluir_ochos_y_nueves else (1, 2, 3, 4, 5, 6, 7, 10, 11, 12)
        nombres = {1: "As", 10: "Sota", 11: "Caballo", 12: "Rey"}
    elif tipo == "francesa":
        if incluir_ochos_y_nueves:
            raise ValueError("La opción de 48 cartas solo corresponde a la española")
        palos = ("corazones", "diamantes", "treboles", "picas")
        valores = range(1, 14)
        nombres = {1: "As", 11: "J", 12: "Q", 13: "K"}
    else:
        raise ValueError("Tipo de baraja desconocido: usa espanola o francesa")
    cartas = [Carta(tipo, palo, valor, nombres.get(valor, str(valor)))
              for palo in palos for valor in valores]
    if mezclar:
        random.Random(semilla).shuffle(cartas)
    return cartas
