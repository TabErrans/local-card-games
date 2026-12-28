import contextlib
import hashlib
import io
from engine import serialization as json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from . import learning as module
from .rules import Game
from .network import basic,BASE_MODEL


class LearningTest(unittest.TestCase):
    def test_historical_games_replay_with_original_rules(self):
        from .dataset import match_examples
        from .rules_v6 import Game as V6
        from .rules_v7 import Game as V7
        for version,cls in [('seven-inclusive-v6',V6),('automatic-pickup-v7',V7)]:
            game=cls(85,variant='auto_four');moves=[]
            while not game.finished and len(moves)<1200:
                action=basic(game.observe(game.turn))
                moves.append(action);game.play(action)
            self.assertTrue(game.finished)
            x,y=match_examples(85,moves,variant='auto_four',rules=version)
            self.assertEqual(len(x),len(moves))
            self.assertEqual(len(y),len(moves))

    def test_legacy_active_is_not_reinterpreted_as_inventory(self):
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/'active.json'
            old=dict(model='aprendido-old.npz',processed=['old'])
            path.write_text(json.dumps(old))
            with patch.object(module,'ACTIVE',path):
                current=module.active()
            self.assertEqual(current['model'],'maestro_v1')
            self.assertEqual(current['legacy_active'],old)
            self.assertEqual(json.loads(path.read_text()),old)

    def test_learns_from_match_and_preserves_models(self):
        p=Game(85,variant='auto_four');move=[]
        while not p.finished and len(move)<1000:
            a=basic(p.observe(p.turn));move.append(a);p.play(a)
        self.assertTrue(p.finished)
        hash_before=hashlib.sha256(BASE_MODEL.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);data=root/'data';matches=data/'matches';models=root/'models'
            matches.mkdir(parents=True)
            file=matches/'prueba.json'
            file.write_text(json.dumps(dict(game_name='shithead',rules='blocked-faceup-v8',seed=85,model='maestro_v1',difficulty='adaptive',variant='auto_four',moves=move)))
            values=dict(DATA=data,MATCHES=matches,MODEL_FILES=models,ACTIVE=data/'activo.json',STATE=data/'aprendizaje.json')
            with patch.multiple(module,**values),contextlib.redirect_stdout(io.StringIO()):
                module.learn()
                state=module.state()
                self.assertEqual(state['state'],'ready')
                self.assertEqual(state['previous_model'],'maestro_v1')
                self.assertEqual(module.active()['family'],'inventory')
                self.assertEqual(module.Network(models/state['model']).parameters[0].shape[0],78)
                self.assertEqual(state['human_matches'],1)
                self.assertEqual(state['human_examples'],len(move))
                self.assertEqual(module.active()['processed'],[module.fingerprint(file)])
                files_before=set(models.iterdir())
                module.learn()
                self.assertEqual(files_before,set(models.iterdir()))
                self.assertTrue((models/state['model']).exists())
        self.assertEqual(hash_before,hashlib.sha256(BASE_MODEL.read_bytes()).hexdigest())


if __name__=='__main__':unittest.main()
