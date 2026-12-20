"""Motor de brisca para dos jugadores, sin interfaz ni estrategias.

Variante: 40 cartas, tres por mano, sin obligación de asistir ni montar,
sin intercambio de triunfo. El ganador de cada baza roba primero y sale.
No se otorgan puntos adicionales por la última baza.
"""

from dataclasses import dataclass
from enum import Enum
from engine.shuffle import shuffled

from decks.deck import baraja

class Palo(Enum):
    OROS = "oros"
    COPAS = "copas"
    ESPADAS = "espadas"
    BASTOS = "bastos"


class Figura(Enum):
    # Número impreso, puntos capturados, fuerza dentro del palo.
    DOS = (2, 0, 1)
    CUATRO = (4, 0, 2)
    CINCO = (5, 0, 3)
    SEIS = (6, 0, 4)
    SIETE = (7, 0, 5)
    SOTA = (10, 2, 6)
    CABALLO = (11, 3, 7)
    REY = (12, 4, 8)
    TRES = (3, 10, 9)
    AS = (1, 11, 10)

    def __init__(self, numero: int, puntos: int, fuerza: int):
        self.numero = numero
        self.puntos = puntos
        self.fuerza = fuerza


@dataclass(frozen=True)
class Carta:
    palo: Palo
    figura: Figura

    @property
    def puntos(self) -> int:
        return self.figura.puntos

    @property
    def fuerza(self) -> int:
        return self.figura.fuerza

    def __str__(self) -> str:
        return f"{self.figura.name.lower()} de {self.palo.value}"


@dataclass(frozen=True)
class Baza:
    salida: int
    primera: Carta
    segunda: Carta
    ganador: int

    @property
    def puntos(self) -> int:
        return self.primera.puntos + self.segunda.puntos


def gana_segunda(primera: Carta, segunda: Carta, triunfo: Palo) -> bool:
    """Una carta de otro palo solo gana si es triunfo."""
    if segunda.palo == primera.palo:
        return segunda.fuerza > primera.fuerza
    return segunda.palo == triunfo


@dataclass(frozen=True)
class Observacion:
    """Información disponible para un agente; excluye mazo y mano rival."""
    jugador: int
    mano: tuple[Carta, ...]
    triunfo: Palo
    carta_de_triunfo: Carta
    turno: int
    mesa: tuple[tuple[int, Carta], ...]
    puntos: tuple[int, int]
    cartas_por_robar: int
    historial: tuple[Baza, ...]
    terminada: bool


class Partida:
    def __init__(self, semilla: int | None = None):
        # La semilla es opcional: permite repetir un reparto para depuración.
        figuras_por_numero = {figura.numero: figura for figura in Figura}
        self._mazo = [Carta(Palo(c.palo), figuras_por_numero[c.valor])
                      for c in baraja("espanola")]
        self._mazo = shuffled(self._mazo, semilla)
        self._manos: list[list[Carta]] = [[], []]
        for _ in range(3):
            for mano in self._manos:
                mano.append(self._mazo.pop(0))
        self.carta_de_triunfo = self._mazo[-1]
        self.triunfo = self.carta_de_triunfo.palo
        self.turno = 0
        self._mesa: list[tuple[int, Carta]] = []
        self._puntos = [0, 0]
        self._historial: list[Baza] = []

    @property
    def terminada(self) -> bool:
        return not any(self._manos) and not self._mesa

    @property
    def puntos(self) -> tuple[int, int]:
        return tuple(self._puntos)

    @property
    def ganador(self) -> int | None:
        """None si hay empate o la partida aún no ha terminado."""
        if not self.terminada or self._puntos[0] == self._puntos[1]:
            return None
        return 0 if self._puntos[0] > self._puntos[1] else 1

    def observar(self, jugador: int) -> Observacion:
        if jugador not in (0, 1):
            raise ValueError("El jugador debe ser 0 o 1")
        return Observacion(
            jugador, tuple(self._manos[jugador]), self.triunfo,
            self.carta_de_triunfo, self.turno, tuple(self._mesa),
            self.puntos, len(self._mazo), tuple(self._historial), self.terminada,
        )

    def jugar(self, jugador: int, carta: Carta) -> Baza | None:
        """Valida una jugada. Devuelve la baza al completarla, o None.

        El motor no elige cartas: recibe la decisión de una persona o agente.
        Una jugada inválida se rechaza antes de modificar el estado.
        """
        if self.terminada:
            raise ValueError("La partida ha terminado")
        if jugador != self.turno:
            raise ValueError("No es el turno de ese jugador")
        if carta not in self._manos[jugador]:
            raise ValueError("La carta no está en la mano del jugador")
        self._manos[jugador].remove(carta)
        self._mesa.append((jugador, carta))
        if len(self._mesa) == 1:
            self.turno = 1 - jugador
            return None

        salida, primera = self._mesa[0]
        respuesta, segunda = self._mesa[1]
        ganador = respuesta if gana_segunda(primera, segunda, self.triunfo) else salida
        baza = Baza(salida, primera, segunda, ganador)
        self._puntos[ganador] += baza.puntos
        self._historial.append(baza)
        self._mesa.clear()
        for siguiente in (ganador, 1 - ganador):
            if self._mazo:
                self._manos[siguiente].append(self._mazo.pop(0))
        self.turno = ganador
        return baza
