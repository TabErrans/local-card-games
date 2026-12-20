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
            self.assertEqual(bridge.prepare_model(42,'hard'),'estratega_v1')
            self.assertEqual(bridge.prepare_model(42,'easy'),'estratega_v1')
            self.assertEqual(bridge.prepare_model(43,'easy'),'initial')

    def test_hard_agent_and_developer_use_inventory_network(self):
        request=dict(seed=987650,difficulty='hard',moves=[])
        state=bridge.process(request,save=False)
        self.assertEqual(state['model'],'estratega_v1')
        self.assertEqual(state['opponent_name'],'Estratega')
        request.update(action='play',move=state['legal_actions'][0])
        state=bridge.process(request,save=False)
        request.update(action='agent',moves=state['moves'])
        state=bridge.process(request,save=False)
        self.assertEqual(len(state['moves']),2)
        request.update(action='developer',moves=state['moves'])
        report=bridge.process(request,save=False)
        self.assertEqual(report['model'],'estratega_v1')
        self.assertTrue(report['decisions'])
        self.assertEqual(Network(model_path('estratega_v1')).parameters[0].shape,(78,32))

    def test_ranking_is_measured_head_to_head(self):
        ranking=bridge.process(dict(action='ranking'),save=False)
        self.assertEqual(sum(m['wins'] for m in ranking['models'])+ranking['truncated'],ranking['games'])
        self.assertEqual(ranking['models'][0]['name'],'Estratega')
