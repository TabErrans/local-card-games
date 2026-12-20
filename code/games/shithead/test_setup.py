import unittest
import numpy as np
from .rules import Game
from .network import inputs,Network,basic
from .dataset import match_examples
from .bridge import process


class SetupTest(unittest.TestCase):
    def test_setup_choices_and_card_conservation(self):
        for kind in ['french','spanish','spanish48']:
            p=Game(3,kind);face_down=[row[:] for row in p.face_down];stock=p.stock[:]
            self.assertEqual(p.turn,0)
            self.assertEqual(len(p.legal_actions()),20)
            hand=p.hands[0][:];visible=p.face_up[0][:]
            chosen_cards=sorted([hand[0],visible[1],visible[2]])
            action=dict(kind='setup',face_up=chosen_cards)
            p.play(action)
            self.assertIn(hand[0],p.face_up[0]);self.assertIn(visible[0],p.hands[0])
            self.assertTrue(p.preparing);self.assertEqual(p.turn,1)
            p.play(basic(p.observe(1)))
            self.assertFalse(p.preparing);self.assertEqual(p.turn,p.start_info['winner'])
            self.assertEqual(p.face_down,face_down);self.assertEqual(p.stock,stock)
            p.check_cards()
            before=repr(p.__dict__)
            with self.assertRaises(ValueError):p.play(action)
            self.assertEqual(before,repr(p.__dict__))

    def test_cannot_choose_hidden_or_duplicate_cards(self):
        p=Game(2);before=repr(p.__dict__)
        for cards in [[p.hands[0][0]]*3,[p.hands[0][0],p.hands[0][1],p.face_down[0][0]]]:
            with self.assertRaises(ValueError):p.play(dict(kind='setup',face_up=sorted(cards)))
        self.assertEqual(before,repr(p.__dict__))

    def test_setup_feature_depends_on_selected_visible_cards(self):
        p=Game(3);v=p.observe(0)
        x=inputs(v,v['legal_actions'][0]);y=inputs(v,v['legal_actions'][-1])
        self.assertEqual(x.shape,(52,));self.assertEqual(x[24],1)
        self.assertFalse(np.array_equal(x[25:],y[25:]))
        self.assertAlmostEqual(float(x[25:38].sum()),1,places=5)
        self.assertAlmostEqual(float(x[38:51].sum()),1,places=5)
        self.assertIn(Network().choose(v),v['legal_actions'])

    def test_setup_is_replayed_and_becomes_training_data(self):
        p=Game(85);actions=[]
        for _ in range(1200):
            a=basic(p.observe(p.turn));actions.append(a);p.play(a)
            if p.finished:break
        self.assertTrue(p.finished)
        self.assertEqual([a['kind'] for a in actions[:2]],['setup','setup'])
        x,y=match_examples(85,actions)
        self.assertEqual(int(np.sum(x[:,24])),2)
        self.assertTrue(np.isfinite(y).all())
        state=process(dict(seed=85,moves=actions),save=False)
        self.assertTrue(state['finished']);self.assertFalse(state['preparing'])

    def test_old_game_can_still_be_loaded(self):
        s=process(dict(seed=2,rules='seven-eight-v2'),save=False)
        self.assertFalse(s['preparing'])
        self.assertNotEqual(s['legal_actions'][0]['kind'],'setup')


if __name__=='__main__':unittest.main()
