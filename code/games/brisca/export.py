"""Exporta barajas y una partida del motor a datos locales para Godot."""
from dataclasses import asdict
import json
from pathlib import Path
import random
from decks.deck import baraja
from games.brisca.rules import Partida

ROOT = Path(__file__).resolve().parents[2]
PALOS = {'oros': 'coins', 'copas': 'cups', 'espadas': 'swords', 'bastos': 'clubs'}


def imagen(tipo, palo, valor):
    nombre = f'card_{PALOS[palo]}_{valor:02}.svg' if tipo == 'espanola' else f'{palo}_{valor:02}.png'
    return f"res://assets/{'spanish' if tipo=='espanola' else 'french'}/{nombre}"


def carta_motor(c):
    return dict(nombre=c.figura.name.title(), palo=c.palo.value, valor=c.figura.numero,
                puntos=c.puntos, imagen=imagen('espanola', c.palo.value, c.figura.numero))


def datos():
    barajas = {}
    for nombre, tipo, completa in [('espanola','espanola',False), ('espanola48','espanola',True), ('francesa','francesa',False)]:
        barajas[nombre] = [dict(asdict(c), imagen=imagen(c.tipo,c.palo,c.valor))
                           for c in baraja(tipo, incluir_ochos_y_nueves=completa)]
    p = Partida()
    rng = random.Random()
    estados = []
    mesa = []
    mensaje = 'Reparto listo. Sale el agente A.'
    while True:
        vista = p.observar(0)
        estados.append(dict(manos=[[carta_motor(c) for c in p.observar(j).mano] for j in (0,1)],
                            puntos=p.puntos, mesa=list(mesa), mensaje=mensaje,
                            mazo=vista.cartas_por_robar, bazas=len(vista.historial)))
        if p.terminada:
            break
        jugador = p.turno
        vista = p.observar(jugador)
        c = rng.choice(vista.mano)
        mesa = [dict(jugador=j, carta=carta_motor(carta)) for j,carta in vista.mesa]
        mesa.append(dict(jugador=jugador,carta=carta_motor(c)))
        baza = p.jugar(jugador,c)
        mensaje = f"Agente {'AB'[jugador]} juega {c}."
        if baza:
            mensaje += f" Gana {'AB'[baza.ganador]}: +{baza.puntos} puntos."
        if p.terminada:
            mensaje += ' Empate.' if p.ganador is None else f" Gana la partida {'AB'[p.ganador]}."
    return dict(barajas=barajas, estados=estados, triunfo=str(p.carta_de_triunfo))


if __name__ == '__main__':
    destino = ROOT / 'interface' / 'data' / 'brisca_replay.json'
    if destino.exists():
        # Conserva la partida anterior al regenerar.
        numero=1
        while (destino.parent/f'datos-anteriores-{numero}.json').exists(): numero+=1
        destino.rename(destino.parent/f'datos-anteriores-{numero}.json')
    destino.write_text(json.dumps(datos(), ensure_ascii=False))
    print(destino)
