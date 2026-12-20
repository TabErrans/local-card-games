from engine import serialization as json
from pathlib import Path
import unittest
from unittest.mock import patch

from . import bridge
from .rules import Game, card_info


class RevealBridgeTest(unittest.TestCase):
    def test_failed_hidden_card_is_exposed_once_after_choice(self):
        fixture = json.loads((Path(__file__).parent / 'fixtures/failed_hidden_reveal.json').read_text())
        game = Game(fixture['seed'])
        for action in fixture['moves']: game.play(action)
        action = fixture['move']
        card = game.face_down[1][action['index']]
        pile = list(game.pile)
        self.assertFalse(game.beats_pile(card))
        with patch.object(bridge, 'load_policy') as policy:
            policy.return_value.choose.return_value = action
            result = bridge.process(dict(fixture, action='agent'), save=False)
        event = result['revelation']
        self.assertEqual(event['card'], card_info(card))
        self.assertEqual(event['pile'], [card_info(c) for c in pile + [card]])
        self.assertTrue(event['collects'])
        self.assertEqual(event['player'], 1)
        self.assertEqual(len(result['moves']), len(fixture['moves']) + 1)
        game.play(action)
        self.assertEqual(result['opponent_hand'], len(game.hands[1]))
        self.assertEqual(result['pile'], [])
        repeated = bridge.process(dict(fixture, moves=result['moves'], action='state'), save=False)
        self.assertIsNone(repeated['revelation'])
