"""Exercise the APK's bundled runtime in a fresh directory, without desktop data."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).parent / 'app/src/main/python'))
import mobile_bootstrap as runtime


class MobileRuntimeTest(unittest.TestCase):
    def test_play_save_learn_and_preserve(self):
        with tempfile.TemporaryDirectory() as directory:
            def call(game, data):
                result = json.loads(runtime.request(directory, game, json.dumps(data)))
                self.assertNotIn('error', result)
                return result
            self.assertTrue(call('setup', {})['ready'])
            self.assertEqual(call('shithead', {'accion': 'history'})['matches'], 0)
            from games.shithead.rules import Partida
            from games.shithead.network import load_policy
            from games.shithead.learning import activo, ruta_modelo, training_files, ESTADO
            from engine.mobile_tasks import _pending
            seed = 123
            model_name = activo()['modelo']
            model = load_policy(ruta_modelo(model_name))
            game = Partida(seed)
            actions = []
            for _ in range(1200):
                action = model.elegir(game.observar(game.turno))
                actions.append(action)
                game.jugar(action)
                if game.terminada:
                    break
                if game.can_claim_block:
                    action = {'tipo': 'bloqueo'}
                    actions.append(action)
                    game.jugar(action)
                    break
            self.assertTrue(game.terminada)
            result = call('shithead', {'accion': 'estado', 'semilla': seed,
                                      'movimientos': actions, 'difficulty': 'adaptive'})
            self.assertTrue(result['terminada'])
            _pending['learning'].result(timeout=60)
            self.assertEqual(len(training_files()), 1)
            record = json.loads(training_files()[0].read_text())
            self.assertEqual(record['modelo'], model_name)
            self.assertEqual(json.loads(ESTADO.read_text())['estado'], 'listo')
            before = activo()
            runtime._ready = False
            call('setup', {})
            self.assertEqual(activo(), before)
            self.assertEqual(call('shithead', {'accion': 'history'})['matches'], 1)
            _pending['learning'].result(timeout=60)


if __name__ == '__main__':
    unittest.main()
