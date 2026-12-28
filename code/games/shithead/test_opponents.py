import tempfile, unittest
from engine import serialization as json
from pathlib import Path
from unittest.mock import patch
from . import bridge
from .network_inventory import Network
from .learning import model_path

class OpponentsTest(unittest.TestCase):
    def test_difficulty_is_pinned_for_the_whole_game(self):
        with tempfile.TemporaryDirectory() as root,patch.object(bridge,'DATA',Path(root)):
            self.assertEqual(bridge.prepare_model(42,'hard'),'maestro_v1')
            self.assertEqual(bridge.prepare_model(42,'easy'),'maestro_v1')
            self.assertEqual(bridge.prepare_model(43,'easy'),'initial')
            self.assertEqual(bridge.prepare_model(44,'medium'),'estratega_v1')

    def test_adaptive_starts_at_maestro_and_keeps_hard_fixed(self):
        from . import learning
        with tempfile.TemporaryDirectory() as root, patch.object(bridge,'DATA',Path(root)), patch.object(learning,'ACTIVE',Path(root)/'selector.json'):
            state=bridge.process(dict(seed=46,difficulty='adaptive',moves=[]),save=True)
            self.assertEqual((state['model'],state['opponent_name']),('maestro_v1','Adaptive · Maestro'))
            matches=Path(root)/'matches'
            matches.mkdir()
            for level in ('hard','adaptive'):
                (matches/(level+'.json')).write_text(json.dumps(dict(game_name='shithead',difficulty=level,model='maestro_v1')))
            with patch.object(learning,'all_training_files',return_value=list(matches.iterdir())):
                self.assertEqual(learning.training_files(),[matches/'adaptive.json'])
            learning.write_json(learning.ACTIVE,dict(family='inventory',model='aprendido-next.npz'))
            self.assertEqual(bridge.prepare_model(47,'adaptive'),'aprendido-next.npz')
            self.assertEqual(bridge.process(dict(seed=47,difficulty='adaptive'),save=False)['model'],'aprendido-next.npz')
            self.assertEqual(bridge.prepare_model(48,'hard'),'maestro_v1')

    def test_old_hard_game_resumes_as_medium(self):
        with tempfile.TemporaryDirectory() as root,patch.object(bridge,'DATA',Path(root)):
            sessions=Path(root)/'sessions'
            sessions.mkdir()
            (sessions/'45.json').write_text(json.dumps(dict(model='estratega_v1',difficulty='hard')))
            state=bridge.process(dict(seed=45,difficulty='hard',moves=[]),save=True)
            self.assertEqual((state['model'],state['difficulty']),('estratega_v1','medium'))

    def test_hard_agent_and_developer_use_inventory_network(self):
        request=dict(seed=987650,difficulty='hard',moves=[])
        state=bridge.process(request,save=False)
        self.assertEqual(state['model'],'maestro_v1')
        self.assertEqual(state['opponent_name'],'Maestro')
        request.update(action='play',move=state['legal_actions'][0])
        state=bridge.process(request,save=False)
        request.update(action='agent',moves=state['moves'])
        state=bridge.process(request,save=False)
        self.assertEqual(len(state['moves']),2)
        request.update(action='developer',moves=state['moves'])
        report=bridge.process(request,save=False)
        self.assertEqual(report['model'],'maestro_v1')
        self.assertTrue(report['decisions'])
        self.assertEqual(Network(model_path('maestro_v1')).parameters[0].shape,(78,32))

    def test_ranking_is_measured_head_to_head(self):
        ranking=bridge.process(dict(action='ranking'),save=False)
        self.assertEqual(sum(m['wins'] for m in ranking['models'])+ranking['truncated'],ranking['games'])
        self.assertEqual(ranking['models'][0]['name'],'Estratega')
