from engine import serialization as json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import history, transfer, learning
from .rules import Game, RULES
from .network import basic


class TransferTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / 'history'
        self.root.mkdir()
        self.patcher = patch.multiple(history, ROOT=self.root, CONFIG=self.root / 'settings.json')
        self.patcher.start()
        self.addCleanup(self.patcher.stop)
        game = Game(85)
        moves = []
        for _ in range(1200):
            action = basic(game.observe(game.turn))
            moves.append(action)
            game.play(action)
            if game.finished: break
        self.assertTrue(game.finished)
        self.record = history.enrich(dict(game_name='shithead', rules=RULES, deck='french',
            variant='classic', three_mode='transparent', seed=85, moves=moves,
            model='estratega_v1', winner=game.winner, result='win'), Game)

    def write_record(self, name, record):
        directory = self.root / RULES / 'matches'
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / name
        path.write_text(json.dumps(record))
        return path

    def test_stats_saved_only_and_duplicates(self):
        self.write_record('one.json', dict(self.record, winner=0))
        self.write_record('duplicate.json', dict(self.record, winner=0))
        self.write_record('two.json', dict(self.record, seed=2, winner=1))
        self.write_record('draw.json', dict(self.record, seed=3, winner=None, result='blocked'))
        self.write_record('unfinished.json', dict(self.record, seed=4, completed=False))
        self.assertEqual(transfer.stats(), dict(wins=1, losses=1, draws=1, incomplete=1,
                                              saved=4, played=3, scope='saved_history'))

    def test_export_replay_import_duplicate_and_scope(self):
        path = self.write_record('original.json', self.record)
        original = path.read_bytes()
        info = transfer.export_history()
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual(info['matches'], 1)
        exported = json.loads(Path(info['path']).read_text())
        self.assertEqual(exported['matches'][0]['record']['model'], 'estratega_v1')
        # A fresh destination receives a replay-validated match; importing twice is idempotent.
        destination = Path(self.tmp.name) / 'destination'
        with patch.multiple(history, ROOT=destination, CONFIG=destination / 'settings.json'):
            self.assertEqual(transfer.import_history(info['path'])['imported'], 1)
            self.assertEqual(transfer.import_history(info['path'])['duplicates'], 1)
            imported = next(transfer.records())
            self.assertEqual(imported['moves'], self.record['moves'])
            with patch.object(learning, 'all_training_files', return_value=history.files()), \
                 patch.object(learning, 'active', return_value={'training_scope': {'root_model': 'another-model.npz'}}):
                self.assertEqual(learning.training_files(), [])
        self.assertEqual(path.read_bytes(), original)

    def test_rejects_bad_file_before_any_write(self):
        valid = dict(id=transfer.match_id(self.record), record=self.record)
        invalid = dict(self.record, moves=[{'kind': 'invalid'}])
        file = Path(self.tmp.name) / 'bad.json'
        file.write_text(json.dumps(dict(format=transfer.FORMAT, version=1, matches=[valid,
            dict(id=transfer.match_id(invalid), record=invalid)])))
        with self.assertRaises((ValueError, KeyError)):
            transfer.import_history(file)
        self.assertEqual(history.files(), [])
        bad_path = dict(self.record, rules='../../elsewhere')
        with self.assertRaises(ValueError): transfer.validate_record(bad_path)

    def test_import_respects_history_limit_without_deletion(self):
        self.write_record('original.json', self.record)
        info = transfer.export_history()
        destination = Path(self.tmp.name) / 'limited'
        with patch.multiple(history, ROOT=destination, CONFIG=destination / 'settings.json'), \
             patch.object(history, 'status', return_value={'used_bytes': 1048576, 'limit_mib': 1}):
            result = transfer.import_history(info['path'])
            self.assertEqual(result['omitted_capacity'], 1)
            self.assertEqual(history.files(), [])
