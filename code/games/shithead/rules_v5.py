"""Optional automatic four-of-a-kind removal; historical rules stay replayable."""
from collections import Counter
from .rules_v4 import Partida as PreviousGame, starting_key, CARTAS, ficha, rango

RULES='four-in-hand-v5'
VARIANTS=('classic','auto_four')


class Partida(PreviousGame):
    def __init__(self,semilla,tipo='francesa',variante='classic'):
        if variante not in VARIANTS:raise ValueError('Variante desconocida')
        self.variante=variante
        self.monton_jugadores=[]
        self.descartes=[]
        super().__init__(semilla,tipo)

    def observar(self,j):
        view=super().observar(j)
        view.update(variante=self.variante,monton_jugadores=tuple(self.monton_jugadores))
        return view

    def retirar_cuartetos(self,j):
        """Automatic: no turn consumed and no change to the table pile."""
        while True:
            ranks=[r for r,n in Counter(rango(c) for c in self.manos[j]).items() if n==4]
            if not ranks:return
            for r in ranks:
                cards=[c for c in self.manos[j] if rango(c)==r]
                self.manos[j]=[c for c in self.manos[j] if rango(c)!=r]
                self.quemadas.extend(cards)
                self.descartes.append(dict(jugador=j,valor=r,cartas=cards,paso=self.pasos))
                self.mensaje+=f' {"Tú retiras" if j==0 else "La red retira"} cuatro {CARTAS[cards[0]].nombre} de la mano; salen del juego sin barrer.'
            self.robar(j)

    def robar(self,j):
        while len(self.manos[j])<3 and self.mazo:self.manos[j].append(self.mazo.pop())

    def finalizar(self,j):
        self.retirar_cuartetos(j)
        if self.restantes(j)==0:
            self.ganador=j
            self.mensaje+=' ¡Has ganado!' if j==0 else ' Gana la red.'

    def jugar(self,accion):
        if self.variante=='classic' or self.preparando:
            return super().jugar(accion)
        if self.terminada:raise ValueError('La partida ha terminado')
        if accion not in self.legales():raise ValueError('Jugada no válida en este turno')
        j=self.turno;fase=self.fase(j);nombre='Tú' if j==0 else 'La red'
        self.pasos+=1
        if accion['tipo']=='recoger':
            if fase=='visibles':
                c=accion['carta'];self.visibles[j].remove(c);self.monton.append(c)
            n=len(self.monton)
            self.manos[j].extend(self.monton);self.monton=[];self.monton_jugadores=[]
            self.turno=1-j;self.mensaje=f'{nombre} recoge {n} cartas.'
            self.finalizar(j)
            return
        if fase=='ocultas':
            i=accion['indice'];c=self.ocultas[j][i];self.ocultas[j][i]=None
            if not self.supera(c):
                self.manos[j].extend(self.monton+[c]);self.monton=[];self.monton_jugadores=[]
                self.turno=1-j;self.mensaje=f'{nombre} revela una carta que no supera; recoge.'
                self.finalizar(j)
                return
            cards=[c]
        else:
            cards=accion['cartas']
            origin=self.manos[j] if fase=='mano' else self.visibles[j]
            for c in cards:origin.remove(c)
        self.monton.extend(cards);self.monton_jugadores.extend([j]*len(cards))
        self.robar(j)
        rank=rango(cards[-1])
        four=(len(self.monton)>=4 and len({rango(c) for c in self.monton[-4:]})==1
              and len(set(self.monton_jugadores[-4:]))>1)
        self.mensaje=f'{nombre} juega {len(cards)} × {CARTAS[cards[0]].nombre}.'
        if rank==10 or four:
            self.quemadas.extend(self.monton);self.monton=[];self.monton_jugadores=[]
            self.mensaje+=' Barre el montón y vuelve a jugar.'
        else:self.turno=1-j
        self.finalizar(j)
        if self.terminada or not self.monton:return
        if rank==8:
            self.turno=j
            self.mensaje+=' El ocho obliga a continuar con 8 o más (o 2/3/10).'
            if self.fase(j)!='ocultas' and not any(a['tipo']=='jugar' for a in self.legales()):
                self.manos[j].extend(self.monton);self.monton=[];self.monton_jugadores=[]
                self.turno=1-j;self.mensaje+=' No puede continuar: recoge.'
                self.finalizar(j)
        elif rank==7:self.mensaje+=' Ahora hay que jugar menos de 7 (o 2/3/10).'
        elif rank==3:self.mensaje+=' El tres conserva el valor anterior sin repetir efectos.'
