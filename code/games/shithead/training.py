"""Entrenamiento inicial local con partidas de Shithead, sin red ni APIs."""
import argparse
import json
from pathlib import Path
import random
import numpy as np
from .rules import Partida
from .network import entradas,Red,basico,aleatorio,MODELO_BASE,FEATURE_COUNT
from .dataset import ejemplos_partida


def generar(inicio,cantidad,max_ejemplos=350000,encoder=entradas):
    rng=random.Random(inicio);xs=[];ys=[];terminadas=0;descartadas=0
    for n in range(cantidad):
        semilla=inicio+n;tipo=['francesa','espanola','espanola48'][n%3];variante=['classic','auto_four'][(n//3)%2];three_mode=['transparent','copy_effect'][(n//6)%2];p=Partida(semilla,tipo,variante,three_mode=three_mode);mov=[]
        for _ in range(1200):
            v=p.observar(p.turno)
            a=basico(v) if rng.random()<.65 else aleatorio(v,rng)
            mov.append(a);p.jugar(a)
            if p.terminada: break
        if not p.terminada: descartadas+=1;continue
        terminadas+=1
        x,y=ejemplos_partida(semilla,mov,tipo,variante,three_mode,encoder=encoder)
        # Muestra distribuida a lo largo de cada partida, sin concentrarse en las primeras.
        limite=max(8,max_ejemplos//cantidad)
        preparacion=list(np.flatnonzero(x[:,24]>0))
        otros=[i for i in range(len(x)) if i not in preparacion]
        indices=preparacion+rng.sample(otros,min(max(0,limite-len(preparacion)),len(otros)))
        xs.append(x[indices]);ys.append(y[indices])
        if (n+1)%1000==0:print(f'Generadas {n+1}/{cantidad} partidas',flush=True)
    return np.concatenate(xs),np.concatenate(ys),dict(terminadas=terminadas,truncadas=descartadas)


def ajustar(parametros,x,y,xv,yv,epocas=40,tasa=.001,include_initial=True):
    ps=[p.copy() for p in parametros];rng=np.random.default_rng(42)
    momentos=[np.zeros_like(p) for p in ps];varianzas=[p.copy() for p in momentos]
    mejor=float('inf');mejores=None;historial=[];t=0
    for epoca in range(epocas+1):
        if epoca:
            indices=rng.permutation(len(x))
            for inicio in range(0,len(indices),512):
                ix=indices[inicio:inicio+512];xb=x[ix];yb=y[ix]
                h=np.tanh(xb@ps[0]+ps[1]);d=2*(h@ps[2]+ps[3]-yb)/len(ix)
                dh=(d@ps[2].T)*(1-h*h)
                gs=[xb.T@dh,dh.sum(0),h.T@d,d.sum(0)]
                t+=1
                for i,g in enumerate(gs):
                    momentos[i]=.9*momentos[i]+.1*g;varianzas[i]=.999*varianzas[i]+.001*g*g
                    ps[i]-=tasa*(momentos[i]/(1-.9**t))/(np.sqrt(varianzas[i]/(1-.999**t))+1e-8)
        pred=np.tanh(xv@ps[0]+ps[1])@ps[2]+ps[3]
        perdida=float(np.mean((pred-yv)**2));historial.append(perdida)
        if (epoca or include_initial) and perdida<mejor:mejor=perdida;mejores=[p.copy() for p in ps]
        if epoca%10==0:print(f'Época {epoca}: MSE validación {perdida:.5f}',flush=True)
    return mejores,historial


def guardar(ruta,ps):
    with Path(ruta).open('xb') as f:np.savez(f,**dict(zip(('w1','b1','w2','b2'),ps)))


def evaluar(red,rival,inicio,cantidad=100):
    rng=random.Random(inicio);victorias=derrotas=truncadas=0
    for n in range(cantidad):
        p=Partida(inicio+n,['francesa','espanola','espanola48'][n%3],['classic','auto_four'][(n//2)%2]);jred=n%2
        for _ in range(1200):
            v=p.observar(p.turno)
            a=red.elegir(v) if p.turno==jred else (basico(v) if rival=='basico' else aleatorio(v,rng))
            p.jugar(a)
            if p.terminada:break
        if not p.terminada:truncadas+=1
        elif p.ganador==jred:victorias+=1
        else:derrotas+=1
    return dict(partidas=cantidad,victorias=victorias,derrotas=derrotas,truncadas=truncadas)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--partidas',type=int,default=10000)
    args=parser.parse_args()
    MODELO_BASE.parent.mkdir(parents=True,exist_ok=True)
    if MODELO_BASE.exists():raise SystemExit('El modelo inicial ya existe; se conserva.')
    x,y,resumen=generar(1000,args.partidas)
    xv,yv,resumen_v=generar(100000,500,20000)
    rng=np.random.default_rng(42)
    ps=[rng.normal(0,.2,(FEATURE_COUNT,32)).astype(np.float32),np.zeros(32,dtype=np.float32),rng.normal(0,.15,(32,1)).astype(np.float32),np.zeros(1,dtype=np.float32)]
    ps,historial=ajustar(ps,x,y,xv,yv)
    guardar(MODELO_BASE,ps)
    # Experiencia simulada conservada para mezclarla con las partidas humanas.
    with MODELO_BASE.with_name('experience_v6.npz').open('xb') as f:
        np.savez_compressed(f,x=x,y=y,xv=xv,yv=yv)
    informe=dict(juego='shithead',variantes=['classic','auto_four'],partidas_solicitadas=args.partidas,simulaciones=resumen,
                 validacion=resumen_v,ejemplos=len(x),ejemplos_preparacion=int(np.sum(x[:,24]>0)),mse_validacion=historial,
                 objetivo='Retorno descontado de resultado final y progreso de cartas; sin información oculta',
                 evaluacion={r:evaluar(Red(),r,200000+10000*i) for i,r in enumerate(['aleatorio','basico'])})
    MODELO_BASE.with_suffix('.json').write_text(json.dumps(informe,indent=2))
    print(json.dumps(informe['evaluacion'],indent=2),flush=True)


if __name__=='__main__':main()
