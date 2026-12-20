import tempfile, unittest, contextlib, io
from engine import serialization as json
from pathlib import Path
from unittest.mock import patch
from . import learning as l
from .rules import Game,RULES
from .network import basic

class TrainingScopeTest(unittest.TestCase):
    def test_only_root_and_descendants_are_selected_without_deleting_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);data=root/'data';matches=data/'matches';models=root/'models'
            matches.mkdir(parents=True);models.mkdir()
            (models/'aprendido-child.json').write_text(json.dumps({'previous_model':'estratega_v1'}))
            (models/'aprendido-grandchild.json').write_text(json.dumps({'previous_model':'aprendido-child.npz'}))
            (data/'active.json').write_text(json.dumps(dict(family='inventory',model='estratega_v1',training_scope={'root_model':'estratega_v1'})))
            for i,name in enumerate(['initial','estratega_v1','aprendido-child.npz','aprendido-grandchild.npz','aprendido-missing.npz']):
                (matches/f'{i}.json').write_text(json.dumps(dict(game_name='shithead',model=name)))
            before={p.name:p.read_bytes() for p in matches.iterdir()}
            with patch.multiple(l,DATA=data,MATCHES=matches,MODEL_FILES=models,ACTIVE=data/'active.json'):
                self.assertEqual([p.name for p in l.training_files()],['1.json','2.json','3.json'])
                self.assertEqual(len(l.all_training_files()),5)
            self.assertEqual(before,{p.name:p.read_bytes() for p in matches.iterdir()})

    def test_incremental_learning_uses_only_selected_human_examples(self):
        g=Game(85,variant='auto_four');moves=[]
        while not g.finished and len(moves)<1200:
            a=basic(g.observe(g.turn));moves.append(a);g.play(a)
        self.assertTrue(g.finished)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);data=root/'data';matches=data/'matches';matches.mkdir(parents=True)
            (matches/'new.json').write_text(json.dumps(dict(game_name='shithead',rules=RULES,seed=85,variant='auto_four',model='estratega_v1',moves=moves)))
            (matches/'old.json').write_text(json.dumps(dict(game_name='shithead',rules=RULES,seed=3,model='initial',moves=[])))
            scope={'root_model':'estratega_v1','id':'test'}
            (data/'active.json').write_text(json.dumps(dict(model='estratega_v1',family='inventory',objective='terminal_draw_01',human_only=True,training_scope=scope,processed=[])))
            with patch.multiple(l,DATA=data,MATCHES=matches,MODEL_FILES=root/'models',ACTIVE=data/'active.json',STATE=data/'status.json'),patch.object(l,'fit',wraps=l.fit) as fit,contextlib.redirect_stdout(io.StringIO()):
                l.learn()
                self.assertEqual(len(fit.call_args.args[1]),len(moves))
                self.assertEqual(l.state()['human_matches'],1)
                self.assertEqual(l.active()['training_scope'],scope)
                self.assertTrue(l.active()['human_only'])
                self.assertTrue((matches/'old.json').exists())
