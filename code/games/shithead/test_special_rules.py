import unittest
from .rules import Game
from .rules_v1 import Game as PreviousGame
from .test_rules import card_id,scenario


class SpecialRulesTest(unittest.TestCase):
    def test_seven_is_inclusive_and_keeps_special_cards(self):
        p=scenario([card_id(6)],[card_id(7)])
        for rank in [2,3,4,5,6,7,10]:self.assertTrue(p.beats_pile(card_id(rank)))
        for rank in [8,9,11,12,13,1]:self.assertFalse(p.beats_pile(card_id(rank)))

    def test_wildcards_are_always_legal_in_both_variants(self):
        for variant in ('classic','auto_four'):
            for previous in range(1,14):
                for special in (2,3,10):
                    c=card_id(special)
                    p=scenario([c,card_id(5)],[card_id(previous,'spades')])
                    p.variant=variant;p.pile_owners=[1]
                    action=dict(kind='play',cards=[c])
                    self.assertIn(action,p.legal_actions())
                    p.play(action)
                    if special==10:
                        self.assertFalse(p.pile)
                        self.assertEqual(p.turn,0)

    def test_sevens_combine_and_transparent_three_keeps_limit(self):
        for variant in ('classic','auto_four'):
            cards=[card_id(7,s) for s in ('hearts','diamonds','clubs','spades')]
            p=scenario(cards[1:]+[card_id(5)],cards[:1])
            p.variant=variant;p.pile_owners=[1]
            p.play(dict(kind='play',cards=sorted(cards[1:])))
            self.assertFalse(p.pile)
            self.assertEqual(p.turn,0)
            p=scenario([cards[1],card_id(5)],[cards[0],card_id(3)])
            p.variant=variant;p.pile_owners=[1,0]
            self.assertTrue(p.beats_pile(cards[1]))
            self.assertFalse(p.beats_pile(card_id(8)))

    def test_eight_requires_same_player_to_continue(self):
        eight=card_id(8);nine=card_id(9)
        p=scenario([eight,nine,card_id(6)],[card_id(4)])
        p.play(dict(kind='play',cards=[eight]))
        self.assertEqual(p.turn,0)
        self.assertIn(dict(kind='play',cards=[nine]),p.legal_actions())
        p.play(dict(kind='play',cards=[nine]))
        self.assertEqual(p.turn,1)

    def test_two_sixes_eight_collects_the_pile(self):
        eight=card_id(8);six=card_id(6);other_six=card_id(6,'spades');four=card_id(4)
        p=scenario([six,other_six,eight],[four])
        p.play(dict(kind='play',cards=[eight]))
        self.assertFalse(p.pile)
        self.assertEqual(set(p.hands[0]),{six,other_six,eight,four})
        self.assertEqual(p.turn,1)

    def test_draw_precedes_eight_continuation(self):
        eight=card_id(8);queen=card_id(12)
        p=scenario([card_id(6),card_id(6,'spades'),eight],[card_id(4)])
        p.stock=[queen]
        p.play(dict(kind='play',cards=[eight]))
        self.assertEqual(p.turn,0)
        self.assertIn(queen,p.hands[0])
        self.assertTrue(p.pile)

    def test_four_eights_burn_without_collecting(self):
        eights=[card_id(8,s) for s in ['hearts','diamonds','clubs','spades']]
        p=scenario([eights[3],card_id(6)],eights[:3])
        p.play(dict(kind='play',cards=[eights[3]]))
        self.assertFalse(p.pile)
        self.assertEqual(p.burned,eights)
        self.assertEqual(p.turn,0)

    def test_last_eight_wins(self):
        eight=card_id(8)
        p=scenario([eight],[])
        p.play(dict(kind='play',cards=[eight]))
        self.assertEqual(p.winner,0)

    def test_previous_rules_remain_available(self):
        p=PreviousGame(2);p.pile=[card_id(7)]
        self.assertTrue(p.beats_pile(card_id(8)))
        self.assertFalse(p.beats_pile(card_id(6)))


if __name__=='__main__':unittest.main()
