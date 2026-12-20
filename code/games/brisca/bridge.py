"""Puente por proceso local, sin sockets ni red. Recibe JSON por argumento.

Godot conserva la semilla y las jugadas. Cada petición reconstruye y valida el
estado usando el motor, y ejecuta como máximo una nueva jugada.
"""
import base64
import json
from pathlib import Path
import sys
from games.brisca.rules import Partida
from games.brisca.network import Red
from games.brisca.export import carta_motor

ROOT=Path(__file__).resolve().parents[2]
MODELO=Path(__file__).parent/'modelo_10000.npz'


def procesar(peticion, guardar=True):
    semilla=int(peticion['semilla'])
    movimientos=[[int(j),palo,int(valor)] for j,palo,valor in peticion.get('movimientos',[])]
    if len(movimientos)>40: raise ValueError('Demasiadas jugadas')
    p=Partida(semilla)
    mesa=[]; mensaje='Tu turno: pulsa una carta de tu mano.'
    def aplicar(jugador, palo, valor):
        nonlocal mesa,mensaje
        vista=p.observar(jugador)
        carta=next((c for c in vista.mano if c.palo.value==palo and c.figura.numero==valor),None)
        if carta is None: raise ValueError('Carta no válida')
        mesa=[dict(jugador=j,carta=carta_motor(c)) for j,c in vista.mesa]
        mesa.append(dict(jugador=jugador,carta=carta_motor(carta)))
        baza=p.jugar(jugador,carta)
        nombre='Tú' if jugador==0 else 'La red'
        mensaje=f'{nombre}: {carta}.'
        if baza:
            mensaje+=f" {'Ganas' if baza.ganador==0 else 'La red gana'} la baza: +{baza.puntos} puntos."
    for movimiento in movimientos:
        aplicar(*movimiento)
    accion=peticion.get('accion','estado')
    if accion=='jugar':
        if p.turno!=0: raise ValueError('Es el turno de la red')
        info=peticion['carta']
        aplicar(0,info['palo'],int(info['valor']))
        movimientos.append([0,info['palo'],int(info['valor'])])
    elif accion=='agente':
        if p.turno!=1: raise ValueError('Es tu turno')
        carta=Red(MODELO).elegir(p.observar(1))
        aplicar(1,carta.palo.value,carta.figura.numero)
        movimientos.append([1,carta.palo.value,carta.figura.numero])
    elif accion!='estado': raise ValueError('Acción desconocida')
    if p.terminada:
        mensaje+=' '+('Empate.' if p.ganador is None else '¡Has ganado!' if p.ganador==0 else 'Gana la red.')
        if guardar:
            directorio=Path(__file__).parent/'data/human_games';directorio.mkdir(parents=True,exist_ok=True)
            try:
                with (directorio/f'partida-{semilla}.json').open('x') as f:
                    json.dump(dict(semilla=semilla,movimientos=movimientos,puntos=p.puntos,modelo=MODELO.name),f)
            except FileExistsError:
                pass
    vista=p.observar(0)
    return dict(movimientos=movimientos,mano=[carta_motor(c) for c in vista.mano],
                cartas_rival=len(p.observar(1).mano),puntos=p.puntos,mesa=mesa,
                triunfo=str(p.carta_de_triunfo),mazo=vista.cartas_por_robar,
                bazas=len(vista.historial),turno=p.turno,terminada=p.terminada,mensaje=mensaje)


if __name__=='__main__':
    try:
        print(json.dumps(procesar(json.loads(base64.b64decode(sys.argv[1], validate=True))),ensure_ascii=False))
    except (ValueError,KeyError,StopIteration,FileNotFoundError) as exc:
        print(json.dumps({'error':str(exc)},ensure_ascii=False))
        sys.exit(1)
