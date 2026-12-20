"""Exercise the APK's bundled runtime in a fresh directory, without desktop data."""
import json
from pathlib import Path
import sys
import subprocess
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).parent / 'app/src/main/python'))
import mobile_bootstrap as runtime


class MobileRuntimeTest(unittest.TestCase):
    def test_update_refreshes_code_and_preserves_user_state(self):
        code = Path(__file__).resolve().parents[1]
        helper = code / 'tools/upgrade_fixture.py'
        runtime_path = code / 'android/app/src/main/python'
        with tempfile.TemporaryDirectory(prefix='cards-update-') as directory:
            root = Path(directory) / 'cards'
            report = Path(directory) / 'report'
            subprocess.run([sys.executable, str(helper), 'create', str(root), str(report),
                            '--bundle', str(runtime_path / 'engine.zip')], check=True)
            (root / 'decks/deck.py').write_text("raise RuntimeError('Old code was not updated')\n")
            child = '''import sys,json
sys.path.insert(0,sys.argv[1])
import mobile_bootstrap
result=json.loads(mobile_bootstrap.request(sys.argv[2],'setup','{}'))
assert result.get('ready'),result
from engine.mobile_tasks import _pending
_pending['learning'].result(timeout=60)
'''
            subprocess.run([sys.executable, '-c', child, str(runtime_path), directory], check=True)
            subprocess.run([sys.executable, str(helper), 'verify', str(root), str(report)], check=True)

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
