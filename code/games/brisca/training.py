"""Generación local de partidas, entrenamiento y evaluación fuera de muestra."""
import argparse
import json
from pathlib import Path
import random
import numpy as np
from games.brisca.rules import Partida, gana_segunda
from games.brisca.network import entradas, Red, MODELO


def ejemplos(inicio, cantidad):
    x, y = [], []
    rng = random.Random(inicio)
    for semilla in range(inicio, inicio+cantidad):
        p = Partida(semilla)
        pendientes = []
        while not p.terminada:
            j = p.turno
            vista = p.observar(j)
            c = rng.choice(vista.mano)
            pendientes.append((j,entradas(vista,c)))
            baza = p.jugar(j,c)
            if baza:
                for jugador, features in pendientes:
                    x.append(features)
                    y.append((baza.puntos if jugador == baza.ganador else -baza.puntos)/22)
                pendientes.clear()
    return np.array(x), np.array(y)[:,None]


def basico(v):
    cartas = list(v.mano)
    if v.mesa:
        ganadoras = [c for c in cartas if gana_segunda(v.mesa[0][1],c,v.triunfo)]
        if ganadoras: cartas = ganadoras
    return min(cartas,key=lambda c:c.puntos*4 + c.fuerza + 15*(c.palo==v.triunfo))


def evaluar(red, rival, inicio):
    rng=random.Random(inicio)
    puntos=[]; victorias=empates=0
    for n in range(300):
        p=Partida(inicio+n); jugador_red=n%2
        while not p.terminada:
            v=p.observar(p.turno)
            c=red.elegir(v) if p.turno==jugador_red else (rng.choice(v.mano) if rival=='aleatorio' else basico(v))
            p.jugar(p.turno,c)
        puntos.append(p.puntos[jugador_red])
        victorias+=p.puntos[jugador_red]>60
        empates+=p.puntos[jugador_red]==60
    return dict(partidas=300,victorias=victorias,empates=empates,puntos_medios=float(np.mean(puntos)))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--partidas', type=int, default=2500)
    parser.add_argument('--modelo', default=str(MODELO))
    args=parser.parse_args()
    destino=Path(args.modelo)
    if destino.exists(): raise SystemExit('Ya existe un modelo; no se sobrescribe automáticamente.')
    x,y=ejemplos(1000,args.partidas)
    xv,yv=ejemplos(100000,500)
    rng=np.random.default_rng(42)
    parametros=[rng.normal(0,.3,(12,32)),np.zeros(32),rng.normal(0,.2,(32,1)),np.zeros(1)]
    momentos=[np.zeros_like(p) for p in parametros]; varianzas=[p.copy() for p in momentos]
    mejor=float('inf'); mejores=None; historial=[]; t=0
    def predecir(datos): return np.tanh(datos@parametros[0]+parametros[1])@parametros[2]+parametros[3]
    for epoca in range(61):
        if epoca:
            for lote in np.array_split(rng.permutation(len(x)),196):
                xb,yb=x[lote],y[lote]
                w1,b1,w2,b2=parametros
                h=np.tanh(xb@w1+b1); d=2*(h@w2+b2-yb)/len(xb)
                dh=(d@w2.T)*(1-h*h)
                gradientes=[xb.T@dh,dh.sum(0),h.T@d,d.sum(0)]
                t+=1
                for i,g in enumerate(gradientes):
                    momentos[i]=.9*momentos[i]+.1*g
                    varianzas[i]=.999*varianzas[i]+.001*g*g
                    parametros[i]-=.002*(momentos[i]/(1-.9**t))/(np.sqrt(varianzas[i]/(1-.999**t))+1e-8)
        perdida=float(np.mean((predecir(xv)-yv)**2))
        historial.append(dict(epoca=epoca,validacion_mse=perdida))
        if perdida<mejor: mejor=perdida; mejores=[p.copy() for p in parametros]
        if epoca%10==0: print(f'Época {epoca}: MSE validación {perdida:.5f}',flush=True)
    np.savez(destino,**dict(zip(('w1','b1','w2','b2'),mejores)))
    informe=dict(objetivo='Puntos netos de la próxima baza / 22; no optimiza el resultado completo de partida',
                 partidas_entrenamiento=args.partidas,partidas_validacion=500,ejemplos=len(x),
                 mse_constante_cero=float(np.mean(yv*yv)),historial=historial,
                 evaluacion={r:evaluar(Red(destino),r,200000+(i*10000)) for i,r in enumerate(['aleatorio','basico'])})
    destino.with_suffix('.json').write_text(json.dumps(informe,indent=2))
    print(json.dumps(informe['evaluacion'],indent=2),flush=True)


if __name__=='__main__': main()
