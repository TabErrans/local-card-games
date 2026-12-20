import unittest
import numpy as np
from .rules import Game
from .network import basic
from .network_inventory import inputs
from .dataset import match_examples

class TerminalObjectiveTest(unittest.TestCase):
    def test_terminal_targets_have_no_card_count_bonus(self):
        g=Game(85,variant='auto_four');moves=[];counts=[0,0]
        while not g.finished and len(moves)<1200:
            counts[g.turn]+=1;a=basic(g.observe(g.turn));moves.append(a);g.play(a)
        self.assertTrue(g.finished)
        _,y=match_examples(85,moves,variant='auto_four',encoder=inputs,objective='terminal_draw_01')
        offset=0
        for player,n in enumerate(counts):
            target=(1 if g.winner==player else -1)*np.power(.97,np.arange(n))
            np.testing.assert_allclose(y[offset:offset+n,0],target,rtol=1e-6)
            offset+=n
