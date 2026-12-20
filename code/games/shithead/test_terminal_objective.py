import unittest
import numpy as np
from .rules import Partida
from .network import basico
from .network_inventory import entradas
from .dataset import ejemplos_partida

class TerminalObjectiveTest(unittest.TestCase):
    def test_terminal_targets_have_no_card_count_bonus(self):
        g=Partida(85,variante='auto_four');moves=[];counts=[0,0]
        while not g.terminada and len(moves)<1200:
            counts[g.turno]+=1;a=basico(g.observar(g.turno));moves.append(a);g.jugar(a)
        self.assertTrue(g.terminada)
        _,y=ejemplos_partida(85,moves,variante='auto_four',encoder=entradas,objective='terminal_draw_01')
        offset=0
        for player,n in enumerate(counts):
            target=(1 if g.ganador==player else -1)*np.power(.97,np.arange(n))
            np.testing.assert_allclose(y[offset:offset+n,0],target,rtol=1e-6)
            offset+=n
