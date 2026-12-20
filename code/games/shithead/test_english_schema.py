"""Regression against synthetic matches captured before the English refactor."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from engine.legacy_schema import normalize
from . import history, transfer, learning
from .network import inputs as base_inputs, load_policy
from .network_inventory import inputs
from .rules import Game

FIXTURE = Path(__file__).with_name('fixtures') / 'english_migration.json'


class EnglishSchemaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixtures = json.loads(FIXTURE.read_text())['matches']
        cls.policy = load_policy(Path(__file__).parent / 'models/taberrans_v1.npz')

    def test_historical_decisions_and_feature_order_are_preserved(self):
        for fixture in self.fixtures:
            record = normalize(fixture['record'])
            with self.subTest(deck=record['deck'], mode=record['three_mode']):
                self.assertEqual(transfer.match_id(record), fixture['id'])
                game = Game(record['seed'], record['deck'], three_mode=record['three_mode'])
                samples = {sample['step']: sample for sample in fixture['samples']}
                for index, expected in enumerate(record['moves']):
                    view = game.observe(game.turn)
                    chosen = self.policy.choose(view)
                    self.assertIn(chosen, view['legal_actions'])
                    # Equivalent ranks in different suits have identical inputs.
                    # BLAS rounding can break that tie differently across CPUs.
                    # Require exact feature equivalence, not merely close scores.
                    np.testing.assert_array_equal(inputs(view, chosen), inputs(view, expected))
                    if index in samples:
                        sample = samples[index]
                        np.testing.assert_array_equal(base_inputs(view, expected),
                            np.array(sample['features'], dtype=np.float32))
                        scores = self.policy.values(np.stack([inputs(view, a) for a in view['legal_actions']]))
                        np.testing.assert_allclose(scores, sample['scores'], rtol=1e-6, atol=1e-7)
                    game.play(expected)
                self.assertEqual(game.winner, record['winner'])

    def test_v1_exports_import_once_without_editing_originals(self):
        fixture = self.fixtures[0]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / 'v1.json'
            source.write_text(json.dumps(dict(format=transfer.FORMAT, version=1,
                matches=[dict(id=fixture['id'], record=fixture['record'])])))
            original = source.read_bytes()
            destination = root / 'history'
            with patch.multiple(history, ROOT=destination, CONFIG=destination / 'settings.json'):
                self.assertEqual(transfer.import_history(source)['imported'], 1)
                self.assertEqual(transfer.import_history(source)['duplicates'], 1)
                exported = json.loads(Path(transfer.export_history()['path']).read_text())
                self.assertEqual(exported['version'], 2)
                self.assertEqual(exported['matches'][0]['id'], fixture['id'])
                self.assertEqual(exported['matches'][0]['record']['deck'], 'french')
            self.assertEqual(source.read_bytes(), original)

    def test_old_active_model_and_lineage_are_read_without_rewriting(self):
        # These literal old keys are deliberate compatibility fixtures.
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            active = root / 'active.json'
            active.write_text(json.dumps(dict(modelo='aprendido-child.npz', family='inventory',
                procesadas=['preserved-hash'], training_scope={'root_model': 'estratega_v1'})))
            (root / 'aprendido-child.json').write_text(json.dumps({'modelo_anterior': 'estratega_v1'}))
            original = active.read_bytes()
            with patch.multiple(learning, ACTIVE=active, MODEL_FILES=root):
                self.assertEqual(learning.active()['processed'], ['preserved-hash'])
                self.assertEqual(learning.active()['model'], 'aprendido-child.npz')
                self.assertTrue(learning.model_in_scope('aprendido-child.npz', 'estratega_v1'))
            self.assertEqual(active.read_bytes(), original)

    def test_python_and_godot_use_the_same_legacy_aliases(self):
        from engine.legacy_schema import ALIASES
        script = Path(__file__).resolve().parents[2] / 'interface/scripts/legacy_schema.gd'
        source = script.read_text()
        aliases = json.loads(source.split('const ALIASES = ', 1)[1].split('\n\nstatic func', 1)[0])
        self.assertEqual(ALIASES, aliases)
