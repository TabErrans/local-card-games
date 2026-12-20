import unittest
import numpy as np
from .network_inventory import inputs
from .network import inputs as old_inputs,Network
from .test_rules import scenario,card_id
from .rules import Game

class InventoryTest(unittest.TestCase):
    def test_retained_threes_and_unchanged_original_features(self):
        cards=[card_id(3),card_id(3,'spades'),card_id(6)]
        g=scenario(cards,[card_id(1)]);v=g.observe(0)
        one=dict(kind='play',cards=cards[:1]);two=dict(kind='play',cards=cards[:2])
        x=inputs(v,one);y=inputs(v,two)
        self.assertEqual(len(x),78)
        np.testing.assert_array_equal(x[:52],old_inputs(v,one))
        self.assertEqual(x[53],.5)
        self.assertEqual(x[66],.25)
        self.assertEqual(y[66],0)
        self.assertEqual(v['hand'],tuple(cards))

    def test_no_hidden_information_and_zero_extension_matches_base(self):
        g=Game(85);v=g.observe(g.turn);a=v['legal_actions'][0]
        x=inputs(v,a)
        g.hands[1-g.turn][0],g.stock[0]=g.stock[0],g.hands[1-g.turn][0]
        g.face_down[0][0],g.face_down[1][0]=g.face_down[1][0],g.face_down[0][0]
        np.testing.assert_array_equal(x,inputs(g.observe(g.turn),a))
        base=Network();w,b,w2,b2=base.parameters
        expanded=np.concatenate([w,np.zeros((26,w.shape[1]),dtype=w.dtype)])
        np.testing.assert_allclose(np.tanh(x@expanded+b)@w2+b2,base.values(x[:52]),atol=1e-6)
