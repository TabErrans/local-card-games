"""Convierte partidas completas en ejemplos con resultado y progreso."""
import numpy as np
from .rules import Partida, RULES
from .rules_v6 import Partida as PartidaV6
from .rules_v7 import Partida as PartidaV7

COMPATIBLE_RULES=(RULES,"automatic-pickup-v7","seven-inclusive-v6")
from .network import entradas


def ejemplos_partida(semilla,movimientos,tipo="francesa",variante="classic",three_mode="transparent",rules=RULES,encoder=entradas,objective="progress"):
    if objective not in ("progress","terminal_draw_01"):raise ValueError("Unknown training objective")
    if rules not in COMPATIBLE_RULES:raise ValueError('Unsupported training rules')
    if rules=='seven-inclusive-v6':p=PartidaV6(semilla,tipo,variante)
    else:
        cls=PartidaV7 if rules=='automatic-pickup-v7' else Partida
        p=cls(semilla,tipo,variante,three_mode=three_mode)
    trayectorias=[[],[]]
    for a in movimientos:
        if a['tipo']=='bloqueo':
            p.jugar(a)
            continue
        j=p.turno;v=p.observar(j);antes=p.restantes(j)
        x=encoder(v,a);p.jugar(a)
        # Progreso propio. Ganar/perder solo se incorpora al terminar la partida.
        recompensa=.04*(antes-p.restantes(j))
        trayectorias[j].append((x,recompensa))
    if not p.terminada: raise ValueError('Solo se entrenan partidas terminadas')
    xs=[];ys=[]
    for j,trayectoria in enumerate(trayectorias):
        retorno=(-.1 if objective=='terminal_draw_01' else 0.0) if getattr(p,'bloqueada',False) else 1.0 if p.ganador==j else -1.0
        for x,recompensa in reversed(trayectoria):
            if objective=="progress":retorno=recompensa+.97*retorno
            xs.append(x);ys.append(retorno)
            if objective=="terminal_draw_01":retorno*=.97
    return np.array(xs,dtype=np.float32),np.array(ys,dtype=np.float32)[:,None]
