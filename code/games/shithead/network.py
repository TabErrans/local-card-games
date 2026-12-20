"""Valor de acciones con información pública: red NumPy 52 → 32 → 1."""
from pathlib import Path
import random
import numpy as np
from .rules import rango

BASE=Path(__file__).parent
MODELO_BASE=BASE/'models'/'initial_v6.npz'
FEATURE_COUNT=52


def entradas(v,a):
    j=v['jugador'];rival=1-j;monton=v['monton']
    tipo=a['tipo'];cs=a.get('cartas',[])
    r=rango(cs[0]) if cs else 0
    repetidas=0
    if monton:
        for c in reversed(monton):
            if rango(c)!=rango(monton[-1]): break
            repetidas+=1
    quema=bool(cs and (r==10 or (monton and r==rango(monton[-1]) and repetidas+len(cs)>=4) or len(cs)==4))
    if v.get("variante")=="auto_four" and r!=10:
        owners=list(v.get("monton_jugadores",()))+[j]*len(cs)
        quema=quema and len(set(owners[-4:]))>1
    # Copied effects use the existing action-rank features; burning was computed
    # above exclusively from printed ranks. Transparent mode is unchanged.
    if r==3 and v.get('three_mode')=='copy_effect':
        r=v.get('effective_rank') or r
    base=np.array([
        len(v['mano'])/52,v['mano_rival']/52,len(v['visibles'][j])/3,len(v['visibles'][rival])/3,
        sum(v['ocultas'][j])/3,sum(v['ocultas'][rival])/3,v['mazo']/34,len(monton)/52,
        (v.get('effective_rank') or 0)/14 if 'effective_rank' in v else rango(monton[-1])/14 if monton else 0,min(repetidas,4)/4,
        float(v['fase']=='mano'),float(v['fase']=='visibles'),float(v['fase']=='ocultas'),
        float(tipo=='recoger'),float(tipo=='ciega'),r/14,len(cs)/4,float(r==2),float(r==10),float(quema),
        sum(rango(c) in (2,3,10) for c in v['mano'])/4,
        sum(rango(c) for c in v['mano'])/(14*max(1,len(v['mano']))),
        v['restantes'][j]/52,v['restantes'][rival]/52,
    ],dtype=np.float32)
    # Durante la preparación se evalúa la distribución final entre mano y mesa.
    extra=np.zeros(27,dtype=np.float32)
    if tipo=='preparar':
        extra[0]=1
        elegidas=set(a['visibles'])
        conjunto=list(v['mano'])+list(v['visibles'][j])
        for c in conjunto:
            indice=(1 if c in elegidas else 14)+(1 if rango(c)==14 else rango(c))-1
            extra[indice]+=1/3
    return np.concatenate([base,extra,np.array([float(v.get("variante")=="auto_four")],dtype=np.float32)])


def basico(v):
    acciones=v['legales']
    if v.get('preparando'):
        disponibles=list(v['mano'])+list(v['visibles'][v['jugador']])
        mejores=sorted(disponibles,key=lambda c:(rango(c) in (2,3,10),rango(c)),reverse=True)[:3]
        return dict(tipo='preparar',visibles=sorted(mejores))
    jugadas=[a for a in acciones if a['tipo']=='jugar']
    if jugadas:
        return min(jugadas,key=lambda a: (rango(a['cartas'][0]) in (2,3,10),rango(a['cartas'][0])-3*len(a['cartas']),-len(a['cartas'])))
    return acciones[0]


def aleatorio(v,rng):
    jugadas=[a for a in v['legales'] if a['tipo']!='recoger']
    return rng.choice(jugadas or v['legales'])


class Red:
    def __init__(self,ruta=MODELO_BASE):
        with np.load(ruta,allow_pickle=False) as m:
            self.parametros=[m[k].copy() for k in ('w1','b1','w2','b2')]

    def valores(self,x):
        w1,b1,w2,b2=self.parametros
        return np.tanh(x@w1+b1)@w2+b2

    def elegir(self,v):
        # No recoger voluntariamente si existe una jugada: coincide con los datos simulados.
        acciones=[a for a in v['legales'] if a['tipo']!='recoger'] or v['legales']
        x=np.stack([entradas(v,a) for a in acciones])
        return acciones[int(np.argmax(self.valores(x)))]


def load_policy(path):
    """Load preserved 52-input models or inventory-aware 78-input models."""
    model=Red(path)
    width=model.parametros[0].shape[0]
    if width==52:return model
    if width==78:
        from .network_inventory import Red as InventoryNetwork
        policy=InventoryNetwork.__new__(InventoryNetwork)
        policy.parametros=model.parametros
        return policy
    raise ValueError(f'Unsupported policy input count: {width}')
