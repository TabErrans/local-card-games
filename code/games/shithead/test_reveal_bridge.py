import json
from pathlib import Path
import unittest
from unittest.mock import patch

from . import bridge
from .rules import Partida, ficha


class RevealBridgeTest(unittest.TestCase):
    def test_failed_hidden_card_is_exposed_once_after_choice(self):
        fixture = json.loads((Path(__file__).parent / 'fixtures/failed_hidden_reveal.json').read_text())
        game = Partida(fixture['semilla'])
        for action in fixture['movimientos']: game.jugar(action)
        action = fixture['jugada']
        card = game.ocultas[1][action['indice']]
        pile = list(game.monton)
        self.assertFalse(game.supera(card))
        with patch.object(bridge, 'load_policy') as policy:
            policy.return_value.elegir.return_value = action
            result = bridge.procesar(dict(fixture, accion='agente'), guardar=False)
        event = result['revelacion']
        self.assertEqual(event['carta'], ficha(card))
        self.assertEqual(event['monton'], [ficha(c) for c in pile + [card]])
        self.assertTrue(event['recoge'])
        self.assertEqual(event['jugador'], 1)
        self.assertEqual(len(result['movimientos']), len(fixture['movimientos']) + 1)
        game.jugar(action)
        self.assertEqual(result['mano_rival'], len(game.manos[1]))
        self.assertEqual(result['monton'], [])
        repeated = bridge.procesar(dict(fixture, movimientos=result['movimientos'], accion='estado'), guardar=False)
        self.assertIsNone(repeated['revelacion'])
