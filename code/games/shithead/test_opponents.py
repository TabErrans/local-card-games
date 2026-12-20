import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from . import bridge
from .network_inventory import Red
from .learning import ruta_modelo

class OpponentsTest(unittest.TestCase):
    def test_difficulty_is_pinned_for_the_whole_game(self):
        with tempfile.TemporaryDirectory() as root,patch.object(bridge,'DATOS',Path(root)):
            self.assertEqual(bridge.preparar_modelo(42,'hard'),'estratega_v1')
            self.assertEqual(bridge.preparar_modelo(42,'easy'),'estratega_v1')
            self.assertEqual(bridge.preparar_modelo(43,'easy'),'inicial')

    def test_hard_agent_and_developer_use_inventory_network(self):
        request=dict(semilla=987650,difficulty='hard',movimientos=[])
        state=bridge.procesar(request,guardar=False)
        self.assertEqual(state['modelo'],'estratega_v1')
        self.assertEqual(state['opponent_name'],'Estratega')
        request.update(accion='jugar',jugada=state['legales'][0])
        state=bridge.procesar(request,guardar=False)
        request.update(accion='agente',movimientos=state['movimientos'])
        state=bridge.procesar(request,guardar=False)
        self.assertEqual(len(state['movimientos']),2)
        request.update(accion='developer',movimientos=state['movimientos'])
        report=bridge.procesar(request,guardar=False)
        self.assertEqual(report['model'],'estratega_v1')
        self.assertTrue(report['decisions'])
        self.assertEqual(Red(ruta_modelo('estratega_v1')).parametros[0].shape,(78,32))

    def test_ranking_is_measured_head_to_head(self):
        ranking=bridge.procesar(dict(accion='ranking'),guardar=False)
        self.assertEqual(sum(m['wins'] for m in ranking['models'])+ranking['truncated'],ranking['games'])
        self.assertEqual(ranking['models'][0]['name'],'Estratega')
