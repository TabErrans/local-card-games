import copy,unittest
import numpy as np
from .rules import Game,RULES
from .network import Network
from .network_inventory import inputs
from .dataset import match_examples
from .bridge import process
from .history import enrich

class BlockClaimTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        g=Game(1);net=Network();moves=[];second=None
        for _ in range(600):
            a=net.choose(g.observe(g.turn));moves.append(a);g.play(a)
            if g.repetitions==2 and second is None:second=copy.deepcopy(g)
            if g.can_claim_block:break
            if g.finished:raise AssertionError('Expected repetition fixture')
        assert g.can_claim_block
        cls.game=g;cls.moves=moves;cls.second=second

    def test_second_occurrence_cannot_be_claimed(self):
        g=copy.deepcopy(self.second);before=repr(g.__dict__)
        with self.assertRaises(ValueError):g.play(dict(kind='blocked'))
        self.assertEqual(before,repr(g.__dict__))
        self.assertFalse(g.finished)

    def test_claim_has_no_winner_and_replays_into_history(self):
        result=process(dict(action='blocked',rules=RULES,seed=1,moves=self.moves),save=False)
        self.assertTrue(result['finished'] and result['blocked'])
        self.assertIsNone(result['winner']);self.assertFalse(result['legal_actions'])
        self.assertFalse(result['can_claim_block'])
        replay=process(dict(seed=1,moves=result['moves']),save=False)
        self.assertTrue(replay['blocked'])
        record=enrich(dict(seed=1,moves=result['moves'],winner=None,result='blocked'),Game)
        self.assertTrue(record['completed'] and record['training_eligible'])
        self.assertEqual(record['result'],'blocked')

    def test_play_can_continue_instead(self):
        g=copy.deepcopy(self.game)
        self.assertFalse(g.finished)
        g.play(Network().choose(g.observe(g.turn)))
        self.assertFalse(g.blocked)

    def test_draw_training_is_negative_point_one_for_both_sides(self):
        moves=self.moves+[dict(kind='blocked')]
        x,y=match_examples(1,moves,encoder=inputs,objective='terminal_draw_01')
        self.assertEqual(len(x),len(self.moves))
        self.assertTrue(np.all(y<0));self.assertTrue(np.all(y>=-.100001))
        self.assertEqual(int(np.isclose(y,-.1).sum()),2)

    def test_full_state_distinguishes_turn_and_card_locations(self):
        g=copy.deepcopy(self.game);key=g.position_key()
        g.turn=1-g.turn;self.assertNotEqual(key,g.position_key())
        g=Game(20);key=g.position_key()
        g.face_down[0][0],g.face_down[1][0]=g.face_down[1][0],g.face_down[0][0]
        self.assertNotEqual(key,g.position_key())
