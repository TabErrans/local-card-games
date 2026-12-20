import random
import unittest

from .bridge import process
from .rules import Game, card_info


class PileInspectionTest(unittest.TestCase):
    def test_inspection_includes_more_than_last_four(self):
        game = Game(451)
        rng = random.Random(12)
        actions = []
        for _ in range(500):
            action = rng.choice(game.observe(game.turn)['legal_actions'])
            actions.append(action)
            game.play(action)
            if len(game.pile) > 4 or game.finished:
                break
        self.assertGreater(len(game.pile), 4)
        result = process({'seed': 451, 'moves': actions}, save=False)
        self.assertEqual(result['full_pile'], [card_info(c) for c in game.pile])
        self.assertEqual(result['pile_size'], len(game.pile))
        self.assertEqual(result['pile'], result['full_pile'][-4:])
