import unittest
import numpy as np
from .test_rules import scenario,card_id
from .rules import Game
from .network import basic,inputs
from .dataset import match_examples
from .bridge import process

class ThreeCopyTest(unittest.TestCase):
    def test_three_on_eight_keeps_turn_in_copy_mode_only(self):
        for variant in ('classic','auto_four'):
            for mode in ('transparent','copy_effect'):
                p=scenario([card_id(3),card_id(9)],[card_id(8)])
                p.variant=variant;p.three_mode=mode;p.pile_owners=[0]
                p.play(dict(kind='play',cards=[card_id(3)]))
                self.assertEqual(p.turn,0 if mode=='copy_effect' else 1)

    def test_copied_eight_without_continuation_collects_own_pile(self):
        p=scenario([card_id(3),card_id(6)],[card_id(8)])
        p.three_mode='copy_effect'
        p.play(dict(kind='play',cards=[card_id(3)]))
        self.assertEqual(p.turn,1);self.assertFalse(p.pile)
        self.assertEqual(set(p.hands[0]),{card_id(3),card_id(6),card_id(8)})
        self.assertEqual(p.automatic_pickups[-1]['player'],0)

    def test_eight_and_three_threes_do_not_burn(self):
        threes=[card_id(3,s) for s in ('hearts','diamonds','clubs')]
        for variant in ('classic','auto_four'):
            p=scenario([threes[2],card_id(9)],[card_id(8)]+threes[:2])
            p.three_mode='copy_effect';p.variant=variant;p.pile_owners=[0,0,0]
            view=p.observe(0);action=dict(kind='play',cards=[threes[2]])
            self.assertEqual(inputs(view,action)[19],0)
            self.assertAlmostEqual(float(inputs(view,action)[15]),8/14,places=6)
            p.play(action)
            self.assertEqual(len(p.pile),4);self.assertFalse(p.burned)
            self.assertEqual(p.turn,0)

    def test_four_printed_threes_still_burn(self):
        cs=[card_id(3,s) for s in ('hearts','diamonds','clubs','spades')]
        for variant in ('classic','auto_four'):
            p=scenario([cs[3],card_id(9)],cs[:3])
            p.three_mode='copy_effect';p.variant=variant;p.pile_owners=[0,1,1]
            p.play(dict(kind='play',cards=[cs[3]]))
            self.assertFalse(p.pile);self.assertEqual(p.turn,0)

    def test_copy_two_seven_empty_and_last_card(self):
        for previous in (None,2,7):
            p=scenario([card_id(3),card_id(9)],[] if previous is None else [card_id(previous)])
            p.three_mode='copy_effect';p.play(dict(kind='play',cards=[card_id(3)]))
            self.assertTrue(p.beats_pile(card_id(7)))
            self.assertEqual(p.beats_pile(card_id(8)),previous!=7)
        p=scenario([card_id(3)],[card_id(8)])
        p.three_mode='copy_effect';p.play(dict(kind='play',cards=[card_id(3)]))
        self.assertEqual(p.winner,0)

    def test_blind_three_repeats_eight_after_reveal(self):
        p=scenario([],[card_id(8)],face_down=[card_id(3),card_id(9),None])
        p.three_mode='copy_effect'
        p.play(dict(kind='blind',index=0))
        self.assertEqual(p.turn,0)
        self.assertEqual(p.legal_actions(),[dict(kind='blind',index=1)])

    def test_replay_and_training_keep_three_mode(self):
        p=Game(85,three_mode='copy_effect');moves=[]
        for _ in range(1200):
            a=basic(p.observe(p.turn));moves.append(a);p.play(a);p.check_cards()
            if p.finished:break
        self.assertTrue(p.finished)
        x,y=match_examples(85,moves,three_mode='copy_effect')
        self.assertTrue(np.isfinite(x).all());self.assertTrue(np.isfinite(y).all())
        result=process(dict(seed=85,three_mode='copy_effect',moves=moves),save=False)
        self.assertTrue(result['finished']);self.assertEqual(result['winner'],p.winner)
        self.assertEqual(result['three_mode'],'copy_effect')

if __name__=='__main__':unittest.main()
