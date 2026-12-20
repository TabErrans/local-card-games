import unittest
from decks.deck import deck


class DecksTest(unittest.TestCase):
    def test_composition(self):
        for kind, full, total in [('spanish', False, 40), ('spanish', True, 48), ('french', False, 52)]:
            cards = deck(kind, include_eights_and_nines=full)
            self.assertEqual(len(cards), total)
            self.assertEqual(len(set(cards)), total)
            self.assertEqual(len({c.suit for c in cards}), 4)
        self.assertNotIn(8, {c.value for c in deck()})

    def test_independence_and_shuffling(self):
        original = deck()
        other = deck()
        other.pop()
        self.assertEqual(len(original), 40)
        shuffled_deck = deck(shuffle=True, seed=42)
        self.assertEqual(set(shuffled_deck), set(original))
        self.assertEqual(shuffled_deck, deck(shuffle=True, seed=42))
        self.assertNotEqual(shuffled_deck, original)

    def test_invalid_kind(self):
        with self.assertRaises(ValueError):
            deck('unknown')
