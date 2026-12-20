import random
import unittest

from .bridge import procesar
from .rules import Partida, ficha


class PileInspectionTest(unittest.TestCase):
    def test_inspection_includes_more_than_last_four(self):
        game = Partida(451)
        rng = random.Random(12)
        actions = []
        for _ in range(500):
            action = rng.choice(game.observar(game.turno)['legales'])
            actions.append(action)
            game.jugar(action)
            if len(game.monton) > 4 or game.terminada:
                break
        self.assertGreater(len(game.monton), 4)
        result = procesar({'semilla': 451, 'movimientos': actions}, guardar=False)
        self.assertEqual(result['monton_completo'], [ficha(c) for c in game.monton])
        self.assertEqual(result['tam_monton'], len(game.monton))
        self.assertEqual(result['monton'], result['monton_completo'][-4:])
