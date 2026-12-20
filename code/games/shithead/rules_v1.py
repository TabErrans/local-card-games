"""Shithead para dos: 2 reinicia, 10/cuatro iguales queman; sin comodines.

As alto. Se reponen tres cartas mientras quede mazo. Después se usan visibles
 y finalmente ocultas. La preparación es fija, sin intercambios iniciales;
 empieza semilla % 2, alternando puestos en las simulaciones.
"""
from itertools import combinations
from engine.shuffle import shuffled
from decks.deck import baraja

CARTAS = tuple(baraja('francesa') + baraja('espanola', incluir_ochos_y_nueves=True))


def rango(c):
    return 14 if CARTAS[c].valor == 1 else CARTAS[c].valor


def ficha(c):
    x=CARTAS[c]
    palos={'oros':'coins','copas':'cups','espadas':'swords','bastos':'clubs'}
    imagen=(f'res://assets/french/{x.palo}_{x.valor:02}.png' if x.tipo=='francesa' else f'res://assets/spanish/card_{palos[x.palo]}_{x.valor:02}.svg')
    return dict(id=c,nombre=x.nombre,palo=x.palo,valor=x.valor,
                imagen=imagen)


class Partida:
    def __init__(self, semilla, tipo='francesa'):
        if tipo not in ('francesa','espanola','espanola48'): raise ValueError('Baraja desconocida')
        self.tipo=tipo
        familia='francesa' if tipo=='francesa' else 'espanola'
        self.cartas_iniciales={i for i,c in enumerate(CARTAS) if c.tipo==familia and not (tipo=='espanola' and c.valor in (8,9))}
        self.semilla=int(semilla)
        self.mazo=shuffled(sorted(self.cartas_iniciales), self.semilla)
        self.ocultas=[[self.mazo.pop() for _ in range(3)] for _ in range(2)]
        self.visibles=[[self.mazo.pop() for _ in range(3)] for _ in range(2)]
        self.manos=[[self.mazo.pop() for _ in range(3)] for _ in range(2)]
        self.monton=[];self.quemadas=[];self.turno=self.semilla%2
        self.ganador=None;self.pasos=0;self.mensaje='La partida está lista.'

    @property
    def terminada(self): return self.ganador is not None

    def restantes(self,j):
        return len(self.manos[j])+len(self.visibles[j])+sum(c is not None for c in self.ocultas[j])

    def fase(self,j):
        if self.manos[j]: return 'mano'
        if self.visibles[j]: return 'visibles'
        return 'ocultas'

    def supera(self,c):
        return not self.monton or rango(c) in (2,10) or rango(self.monton[-1])==2 or rango(c)>=rango(self.monton[-1])

    def legales(self):
        if self.terminada: return []
        j=self.turno;fase=self.fase(j)
        if fase=='ocultas':
            return [dict(tipo='ciega',indice=i) for i,c in enumerate(self.ocultas[j]) if c is not None]
        cartas=self.manos[j] if fase=='mano' else self.visibles[j]
        grupos={}
        for c in cartas:
            if self.supera(c): grupos.setdefault(rango(c),[]).append(c)
        acciones=[]
        for grupo in grupos.values():
            for n in range(1,len(grupo)+1):
                acciones.extend(dict(tipo='jugar',cartas=list(combo)) for combo in combinations(sorted(grupo),n))
        if self.monton:
            if fase=='mano': acciones.append(dict(tipo='recoger'))
            else: acciones.extend(dict(tipo='recoger',carta=c) for c in cartas)
        return acciones

    def observar(self,j):
        """Solo información que puede conocer el jugador; las ocultas son huecos."""
        return dict(tipo=self.tipo,jugador=j,turno=self.turno,mano=tuple(self.manos[j]),
                    visibles=(tuple(self.visibles[0]),tuple(self.visibles[1])),
                    ocultas=(tuple(c is not None for c in self.ocultas[0]),tuple(c is not None for c in self.ocultas[1])),
                    mano_rival=len(self.manos[1-j]),monton=tuple(self.monton),
                    quemadas=tuple(self.quemadas),mazo=len(self.mazo),fase=self.fase(j),
                    restantes=(self.restantes(0),self.restantes(1)),
                    legales=self.legales() if j==self.turno else [],terminada=self.terminada,ganador=self.ganador)

    def jugar(self,accion):
        if self.terminada: raise ValueError('La partida ha terminado')
        if accion not in self.legales(): raise ValueError('Jugada no válida en este turno')
        j=self.turno;fase=self.fase(j);nombre='Tú' if j==0 else 'La red'
        self.pasos+=1
        if accion['tipo']=='recoger':
            if fase=='visibles':
                c=accion['carta'];self.visibles[j].remove(c);self.monton.append(c)
            n=len(self.monton);self.manos[j].extend(self.monton);self.monton=[]
            self.turno=1-j;self.mensaje=f'{nombre} recoge {n} cartas.'
            return
        if fase=='ocultas':
            i=accion['indice'];c=self.ocultas[j][i];self.ocultas[j][i]=None
            if not self.supera(c):
                self.manos[j].extend(self.monton+[c]);self.monton=[];self.turno=1-j
                self.mensaje=f'{nombre} descubre {CARTAS[c].nombre} de {CARTAS[c].palo}: no supera; recoge.'
                return
            jugadas=[c]
        else:
            jugadas=accion['cartas']
            origen=self.manos[j] if fase=='mano' else self.visibles[j]
            for c in jugadas: origen.remove(c)
        self.monton.extend(jugadas)
        while len(self.manos[j])<3 and self.mazo: self.manos[j].append(self.mazo.pop())
        quemar=rango(jugadas[-1])==10 or (len(self.monton)>=4 and len({rango(c) for c in self.monton[-4:]})==1)
        self.mensaje=f"{nombre} juega {len(jugadas)} × {CARTAS[jugadas[0]].nombre}."
        if quemar:
            self.quemadas.extend(self.monton);self.monton=[]
            self.mensaje+=' Quema el montón y vuelve a jugar.'
        else: self.turno=1-j
        if self.restantes(j)==0:
            self.ganador=j;self.mensaje+=' ¡Has ganado!' if j==0 else ' Gana la red.'

    def comprobar_cartas(self):
        todas=self.mazo+self.monton+self.quemadas+sum(self.manos,[])+sum(self.visibles,[])
        todas += [c for fila in self.ocultas for c in fila if c is not None]
        assert len(todas)==len(self.cartas_iniciales) and set(todas)==self.cartas_iniciales
