import random
import unittest
from games.brisca.rules import Card, Rank, Suit, Game, second_card_wins


class RulesTest(unittest.TestCase):
    def test_points_and_strength(self):
        self.assertEqual(sum(f.points for f in Rank) * 4, 120)
        self.assertTrue(second_card_wins(Card(Suit.COINS, Rank.THREE), Card(Suit.COINS, Rank.ACE), Suit.CUPS))
        self.assertTrue(second_card_wins(Card(Suit.COINS, Rank.ACE), Card(Suit.CUPS, Rank.TWO), Suit.CUPS))
        self.assertFalse(second_card_wins(Card(Suit.COINS, Rank.TWO), Card(Suit.CLUBS, Rank.ACE), Suit.CUPS))

    def test_invalid_moves_do_not_mutate(self):
        p = Game(42)
        before = p.observe(0)
        with self.assertRaises(ValueError):
            p.play(1, p.observe(1).hand[0])
        with self.assertRaises(ValueError):
            p.play(0, p.observe(1).hand[0])
        self.assertEqual(p.observe(0), before)

    def test_complete_matches(self):
        for seed in range(100):
            p = Game(seed)
            rng = random.Random(seed)
            plays = []
            while not p.finished:
                turn = p.turn
                view = p.observe(turn)
                card = rng.choice(view.hand)
                plays.append(card)
                other_hand = p.observe(1 - turn).hand
                trick = p.play(turn, card)
                if trick is not None:
                    self.assertEqual(p.turn, trick.winner)
                    if view.cards_to_draw:
                        self.assertEqual(len(p.observe(turn).hand), len(view.hand))
                        self.assertEqual(len(p.observe(1-turn).hand), len(other_hand)+1)
            self.assertEqual(len(plays), 40)
            self.assertEqual(len(set(plays)), 40)
            self.assertEqual(sum(p.points), 120)
            self.assertEqual(len(p.observe(0).history), 20)
            self.assertEqual(p.observe(0).cards_to_draw, 0)
            with self.assertRaises(ValueError):
                p.play(0, plays[0])

    def test_reproducible_seed(self):
        self.assertEqual(Game(42).observe(0), Game(42).observe(0))


if __name__ == '__main__':
    unittest.main()
