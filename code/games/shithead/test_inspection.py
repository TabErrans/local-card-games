import unittest
from .rules import Game, starting_key, RULES
from .network import Network, basic
from .inspection import inspect_game, inspect_decision, card_name
from .bridge import process
from .test_rules import card_id, scenario


class InspectionTest(unittest.TestCase):
    def test_start_keys(self):
        key=lambda ranks: starting_key([card_id(r) for r in ranks])
        self.assertLess(key([4,4,4]),key([4,4,5]))
        self.assertLess(key([4,4,5]),key([4,5,6]))
        self.assertLess(key([4,5,6]),key([5,2,3]))
        self.assertLess(key([1,1,1]),key([2,2,3]))

    def test_start_after_swaps_and_free_opening(self):
        for seed in range(40):
            p=Game(seed)
            for _ in range(2):p.play(basic(p.observe(p.turn)))
            keys=[starting_key(m) for m in p.hands]
            if keys[0]!=keys[1]:self.assertEqual(p.turn,0 if keys[0]<keys[1] else 1)
            self.assertEqual(p.start_info['winner'],p.turn)
            for c in p.hands[p.turn]:
                self.assertIn(dict(kind='play',cards=[c]),p.legal_actions())

    def test_equal_combinations_are_reproducible(self):
        results=[]
        for _ in range(2):
            p=Game(7)
            p.hands=[[card_id(r,s) for r in (4,5,6)] for s in ('hearts','spades')]
            for _ in range(2):
                p.play(dict(kind='setup',face_up=sorted(p.face_up[p.turn])))
            self.assertTrue(p.start_info['tie'])
            results.append(p.turn)
        self.assertEqual(*results)

    def test_three_copies_value_not_extra_turn(self):
        three=card_id(3)
        for previous in (7,8,1):
            p=scenario([three,card_id(5)],[card_id(previous)])
            p.play(dict(kind='play',cards=[three]))
            self.assertEqual(p.turn,1)
            self.assertEqual(p.pile_rank(),14 if previous==1 else previous)
            self.assertEqual(p.beats_pile(card_id(6)),previous==7)
            self.assertTrue(p.beats_pile(card_id(3,'spades')))
        for pile in ([],[card_id(2)],[card_id(3,'spades')]):
            p=scenario([three,card_id(5)],pile)
            p.play(dict(kind='play',cards=[three]))
            self.assertTrue(p.beats_pile(card_id(4)))

    def test_transparent_chain_and_physical_four(self):
        threes=[card_id(3,s) for s in ('hearts','spades','clubs','diamonds')]
        p=scenario([threes[2],card_id(5)],[card_id(1)]+threes[:2])
        p.play(dict(kind='play',cards=[threes[2]]))
        self.assertEqual(p.pile_rank(),14)
        self.assertTrue(p.pile)
        p=scenario([threes[3],card_id(5)],threes[:3])
        p.play(dict(kind='play',cards=[threes[3]]))
        self.assertFalse(p.pile)
        self.assertEqual(p.turn,0)

    def test_human_play_and_ai_result_keep_separate_piles(self):
        moves = [dict(kind='setup', face_up=[2, 28, 35]),
                 dict(kind='setup', face_up=[7, 15, 20]),
                 dict(kind='play', cards=[4, 30]),
                 dict(kind='play', cards=[17, 43])]
        report = process(dict(seed=97, moves=moves, difficulty='hard',
                              action='developer'), save=False)
        human = report['last_human']
        self.assertEqual(human['played'], ['5 of hearts', '5 of clubs'])
        self.assertEqual(human['pile_after'], human['played'])
        self.assertEqual(human['next_player'], 1)
        ai = next(d for d in report['decisions'] if d['index'] == 3)
        self.assertEqual(ai['last_human'], human)
        self.assertEqual(ai['result']['pile_after'], [])
        self.assertEqual(ai['result']['next_player'], 1)
        self.assertIsNone(ai['result']['outcome']['collector'])
        self.assertTrue(report['decisions'][-1]['pending'])
        self.assertNotIn('result', report['decisions'][-1])

    def test_report_matches_real_policy_without_mutating_game(self):
        p=Game(20);network=Network();moves=[]
        for _ in range(12):
            action=network.choose(p.observe(p.turn))
            if p.turn==1:
                before=repr(p.__dict__)
                decision=inspect_decision(p,network,len(moves),action)
                selected=next(r for r in decision['options'] if r['selected'])
                self.assertEqual(selected['action'],action)
                self.assertTrue(selected['played'])
                self.assertEqual(before,repr(p.__dict__))
            moves.append(action);p.play(action)
        report=inspect_game(Game,20,'french',moves,network,'initial',RULES)
        self.assertEqual(report['current'],[[card_name(c) for c in m] for m in p.hands])
        self.assertEqual(report['start'],p.start_info)
        normal=process(dict(seed=20,difficulty='easy',moves=moves),save=False)
        dev=process(dict(seed=20,difficulty='easy',moves=moves,action='developer'),save=False)
        self.assertEqual(dev,report)
        self.assertNotIn('current',normal)
        self.assertNotIn('face_down',dev)
        self.assertNotIn('stock',dev)


if __name__=='__main__':unittest.main()
