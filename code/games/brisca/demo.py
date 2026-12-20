"""Ejemplo de uso en terminal. Los agentes de ejemplo eligen al azar."""
import random
from games.brisca.rules import Partida


def main():
    partida = Partida()
    agente = random.Random()
    print(f"Triunfo: {partida.carta_de_triunfo}")
    while not partida.terminada:
        jugador = partida.turno
        observacion = partida.observar(jugador)
        carta = agente.choice(observacion.mano)
        print(f"Jugador {jugador + 1}: {carta}")
        baza = partida.jugar(jugador, carta)
        if baza is not None:
            print(f"  Gana {baza.ganador + 1}: +{baza.puntos} puntos")
    print(f"Puntuación final: {partida.puntos}")
    print("Empate" if partida.ganador is None else f"Gana {partida.ganador + 1}")


if __name__ == "__main__":
    main()
