import random
import unittest
import numpy as np
from .rules import Game, card_rank
from .test_rules import card_id
from .network import Network, basic, random_policy, inputs
from .dataset import match_examples
from .bridge import process


def four(rank):return [card_id(rank,s) for s in ('hearts','diamonds','clubs','spades')]


def scenario(variant='auto_four'):
    p=Game(2,variant=variant)
    p.prepared=[True,True];p.turn=0;p.stock=[]
    p.hands=[[card_id(9)],[card_id(9,'spades')]]
    p.face_up=[[],[]];p.face_down=[[None]*3,[None]*3]
    return p


class FourTest(unittest.TestCase):
    def test_all_partitions_across_players_burn(self):
        for variant in ('classic','auto_four'):
            for pattern in ((1,3),(2,2),(3,1),(1,2,1),(1,1,1,1)):
                p=scenario(variant);cards=four(6);offset=0;actions=[]
                for i,n in enumerate(pattern):
                    group=cards[offset:offset+n];offset+=n
                    p.hands[i%2].extend(group)
                    actions.append(dict(kind='play',cards=sorted(group)))
                for i,action in enumerate(actions):
                    self.assertEqual(p.turn,i%2)
                    p.play(action)
                    self.assertEqual(not p.pile,i==len(actions)-1)
                self.assertEqual(set(p.burned),set(cards))
                self.assertEqual(p.turn,(len(actions)-1)%2)

    def test_four_is_not_wildcard(self):
        p=scenario('classic');cards=four(6)
        p.hands[0]+=cards;p.pile=[card_id(9,'diamonds')]
        a=dict(kind='play',cards=sorted(cards));before=repr(p.__dict__)
        with self.assertRaises(ValueError):p.play(a)
        self.assertEqual(before,repr(p.__dict__))
        p.pile=[card_id(7)]
        p.play(a)
        self.assertFalse(p.pile)
        for variant in ('classic','auto_four'):
            p=scenario(variant);p.hands[0]+=cards[:2];p.pile=[card_id(9,'diamonds')]
            with self.assertRaises(ValueError):p.play(dict(kind='play',cards=cards[:2]))

    def test_automatic_removal_neither_burns_nor_uses_turn(self):
        p=scenario();cards=four(6);p.hands[0]+=cards
        p.pile=[card_id(9,'diamonds')];p.pile_owners=[1]
        p.remove_four_of_a_kind(0)
        self.assertEqual(p.turn,0)
        self.assertEqual(p.pile,[card_id(9,'diamonds')])
        self.assertEqual(set(p.burned),set(cards))
        self.assertEqual(p.hands[0],[card_id(9)])
        self.assertEqual(len(p.discards),1)

    def test_collecting_completes_four_and_records_it(self):
        p=scenario();cards=four(6);p.hands[0]+=cards[:3]
        p.pile=[cards[3],card_id(1)];p.pile_owners=[1,1]
        p.play(dict(kind='pickup'))
        self.assertEqual(p.hands[0],[card_id(9),card_id(1)])
        self.assertEqual(set(p.burned),set(cards))
        self.assertEqual(p.turn,1)
        self.assertEqual(p.discards[0]['step'],1)

    def test_forced_pickup_removes_four_but_keeps_other_cards(self):
        p=scenario();cards=four(6);p.hands[0]=cards[:3]
        p.pile=cards[3:]+[card_id(1)];p.pile_owners=[1,1]
        p.play(dict(kind='pickup'))
        self.assertIsNone(p.winner)
        self.assertEqual(p.hands[0],[card_id(1)])

    def test_four_eights_from_same_player_do_not_burn(self):
        p=scenario();cards=four(8)
        p.pile=cards[:3];p.pile_owners=[0]*3
        p.hands[0].append(cards[3])
        p.play(dict(kind='play',cards=cards[3:]))
        self.assertEqual(p.pile,cards)
        self.assertEqual(p.turn,0)
        self.assertFalse(p.burned)

    def test_model_knows_variant(self):
        p=Game(42);q=Game(42,variant='auto_four')
        x=inputs(p.observe(0),p.legal_actions()[0]);y=inputs(q.observe(0),q.legal_actions()[0])
        self.assertEqual(x.shape,(52,));np.testing.assert_equal(x[:-1],y[:-1])
        self.assertEqual(x[-1],0);self.assertEqual(y[-1],1)

    def test_replay_training_and_card_conservation(self):
        rng=random.Random(44);complete=0;discarded=0
        for seed in range(40):
            deck=['french','spanish','spanish48'][seed%3]
            p=Game(seed,deck,'auto_four');moves=[]
            for _ in range(1200):
                action=random_policy(p.observe(p.turn),rng)
                moves.append(action);p.play(action);p.check_cards()
                for hand in p.hands:
                    self.assertFalse(any(sum(card_rank(c)==card_rank(d) for d in hand)==4 for c in hand))
                self.assertEqual(len(p.pile),len(p.pile_owners))
                if p.finished:break
            discarded+=len(p.discards)
            if not p.finished:continue
            complete+=1
            x,y=match_examples(seed,moves,deck,'auto_four')
            self.assertTrue(np.all(x[:,-1]==1));self.assertTrue(np.isfinite(y).all())
            state=process(dict(seed=seed,deck=deck,variant='auto_four',moves=moves),save=False)
            self.assertEqual(state['winner'],p.winner)
            self.assertEqual(state['discards'],p.discards)
        self.assertGreater(complete,30);self.assertGreater(discarded,0)

    def test_old_model_and_rules_replay(self):
        state=process(dict(seed=42,rules='transparent-start-v4'),save=False)
        moves=[state['legal_actions'][0]]
        state=process(dict(seed=42,rules='transparent-start-v4',moves=moves,action='agent'),save=False)
        self.assertEqual(len(state['moves']),2)


if __name__=='__main__':unittest.main()
