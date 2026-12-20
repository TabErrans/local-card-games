from engine import serialization as json
from pathlib import Path
import random
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from .rules import Game,CARDS,card_rank
from .network import basic,random_policy,Network,inputs,BASE_MODEL
from .dataset import match_examples
from .bridge import process


def card_id(value,suit='hearts'):
    return next(i for i,c in enumerate(CARDS) if c.value==value and c.suit==suit)


def scenario(hand,pile,face_up=None,face_down=None):
    p=Game(2);p.prepared=[True,True];p.turn=0;p.stock=[];p.hands=[hand,[card_id(2,'spades')]]
    p.face_up=[face_up or [],[]];p.face_down=[face_down or [None,None,None],[None,None,None]]
    p.pile=pile;p.burned=[]
    return p


class EngineTest(unittest.TestCase):
    def test_spanish_decks(self):
        for kind,total in [('french',52),('spanish',40),('spanish48',48)]:
            p=Game(2,kind)
            self.assertEqual(len(p.initial_cards),total)
            p.check_cards()
            self.assertEqual(p.observe(0)['kind'],kind)
            if kind!='french':
                self.assertTrue(all(CARDS[c].kind=='spanish' for c in p.initial_cards))
                jack=next(c for c in p.initial_cards if CARDS[c].value==10)
                self.assertEqual(card_rank(jack),10)
                p.prepared=[True,True];p.turn=0;p.stock=[];p.hands[0]=[jack];p.pile=[]
                p.play(dict(kind='play',cards=[jack]))
                self.assertFalse(p.pile)
                self.assertEqual(p.turn,0)

    def test_invalid_action_does_not_mutate(self):
        p=Game(2);before=repr(p.__dict__)
        with self.assertRaises(ValueError):p.play(dict(kind='play',cards=[999]))
        self.assertEqual(before,repr(p.__dict__))

    def test_two_and_ten_over_ace(self):
        for value in [2,10]:
            c=card_id(value);p=scenario([c,card_id(4)],[card_id(1)])
            p.play(dict(kind='play',cards=[c]))
            if value==10:
                self.assertEqual(p.pile,[]);self.assertEqual(p.turn,0)
            else:
                self.assertEqual(p.turn,1);self.assertTrue(p.beats_pile(card_id(3)))

    def test_four_equal_cards_burn(self):
        cs=[i for i,c in enumerate(CARDS) if c.value==6]
        p=scenario([cs[3],card_id(4)],cs[:3])
        p.play(dict(kind='play',cards=[cs[3]]))
        self.assertFalse(p.pile);self.assertEqual(p.turn,0);self.assertEqual(len(p.burned),4)

    def test_invalid_hidden_card_does_not_win(self):
        c=card_id(4);p=scenario([],[card_id(1)],face_down=[c,None,None])
        p.play(dict(kind='blind',index=0))
        self.assertFalse(p.finished);self.assertEqual(len(p.hands[0]),2)
        self.assertFalse(p.pile);self.assertEqual(p.turn,1)

    def test_face_up_pickup_and_phases(self):
        c=card_id(4);p=scenario([],[card_id(1)],face_up=[c,card_id(5)])
        self.assertEqual(p.phase(0),'face_up')
        p.play(dict(kind='pickup'))
        self.assertNotIn(c,p.hands[0]);self.assertIn(c,p.face_up[0])
        self.assertEqual(p.phase(0),'hand')

    def test_hidden_information(self):
        p=Game(2);view=p.observe(0)
        p.face_down[0][0],p.face_down[1][0]=p.face_down[1][0],p.face_down[0][0]
        p.hands[1][0],p.stock[0]=p.stock[0],p.hands[1][0]
        self.assertEqual(view,p.observe(0))
        a=view['legal_actions'][0]
        np.testing.assert_array_equal(inputs(view,a),inputs(p.observe(0),a))

    def test_complete_matches_and_conservation(self):
        rng=random.Random(44);red=Network();finished_games=0
        for seed in range(60):
            p=Game(seed)
            for _ in range(1000):
                v=p.observe(p.turn)
                a=(red.choose(v) if p.turn==0 else basic(v)) if seed%3==0 else random_policy(v,rng)
                p.play(a);p.check_cards()
                if p.finished:break
            if p.finished:
                finished_games+=1;self.assertEqual(p.remaining(p.winner),0)
        self.assertGreater(finished_games,40)

    def test_complete_match_examples(self):
        p=Game(85);move=[]
        for _ in range(1000):
            a=basic(p.observe(p.turn));move.append(a);p.play(a)
            if p.finished:break
        self.assertTrue(p.finished)
        x,y=match_examples(85,move)
        self.assertEqual(x.shape,(len(move),52));self.assertTrue(np.isfinite(y).all())
        with self.assertRaises(ValueError):match_examples(85,move[:-1])

    def test_bridge_does_not_reveal_face_down(self):
        s=process(dict(seed=2),save=False)
        self.assertEqual(len(s['hand']),3)
        self.assertTrue(all(isinstance(x,bool) for row in s['face_down'] for x in row))
        self.assertNotIn('stock_cards',s)
        a=s['legal_actions'][0]
        s=process(dict(seed=2,action='play',move=a),save=False)
        self.assertEqual(len(s['moves']),1)


if __name__=='__main__':unittest.main()
