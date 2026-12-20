import unittest
import numpy as np
from .network_inventory import entradas
from .network import entradas as old_inputs,Red
from .test_rules import escenario,id_carta
from .rules import Partida

class InventoryTest(unittest.TestCase):
    def test_retained_threes_and_unchanged_original_features(self):
        cards=[id_carta(3),id_carta(3,'picas'),id_carta(6)]
        g=escenario(cards,[id_carta(1)]);v=g.observar(0)
        one=dict(tipo='jugar',cartas=cards[:1]);two=dict(tipo='jugar',cartas=cards[:2])
        x=entradas(v,one);y=entradas(v,two)
        self.assertEqual(len(x),78)
        np.testing.assert_array_equal(x[:52],old_inputs(v,one))
        self.assertEqual(x[53],.5)
        self.assertEqual(x[66],.25)
        self.assertEqual(y[66],0)
        self.assertEqual(v['mano'],tuple(cards))

    def test_no_hidden_information_and_zero_extension_matches_base(self):
        g=Partida(85);v=g.observar(g.turno);a=v['legales'][0]
        x=entradas(v,a)
        g.manos[1-g.turno][0],g.mazo[0]=g.mazo[0],g.manos[1-g.turno][0]
        g.ocultas[0][0],g.ocultas[1][0]=g.ocultas[1][0],g.ocultas[0][0]
        np.testing.assert_array_equal(x,entradas(g.observar(g.turno),a))
        base=Red();w,b,w2,b2=base.parametros
        expanded=np.concatenate([w,np.zeros((26,w.shape[1]),dtype=w.dtype)])
        np.testing.assert_allclose(np.tanh(x@expanded+b)@w2+b2,base.valores(x[:52]),atol=1e-6)
