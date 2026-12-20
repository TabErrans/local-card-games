import contextlib
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from . import learning as modulo
from .rules import Partida
from .network import basico,MODELO_BASE


class AprendizajeTest(unittest.TestCase):
    def test_historical_games_replay_with_original_rules(self):
        from .dataset import ejemplos_partida
        from .rules_v6 import Partida as V6
        from .rules_v7 import Partida as V7
        for version,cls in [('seven-inclusive-v6',V6),('automatic-pickup-v7',V7)]:
            game=cls(85,variante='auto_four');moves=[]
            while not game.terminada and len(moves)<1200:
                action=basico(game.observar(game.turno))
                moves.append(action);game.jugar(action)
            self.assertTrue(game.terminada)
            x,y=ejemplos_partida(85,moves,variante='auto_four',rules=version)
            self.assertEqual(len(x),len(moves))
            self.assertEqual(len(y),len(moves))

    def test_legacy_active_is_not_reinterpreted_as_inventory(self):
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/'active.json'
            old=dict(modelo='aprendido-old.npz',procesadas=['old'])
            path.write_text(json.dumps(old))
            with patch.object(modulo,'ACTIVO',path):
                current=modulo.activo()
            self.assertEqual(current['modelo'],'estratega_v1')
            self.assertEqual(current['legacy_active'],old)
            self.assertEqual(json.loads(path.read_text()),old)

    def test_entrena_con_partida_y_conserva_modelos(self):
        p=Partida(85,variante='auto_four');mov=[]
        while not p.terminada and len(mov)<1000:
            a=basico(p.observar(p.turno));mov.append(a);p.jugar(a)
        self.assertTrue(p.terminada)
        hash_antes=hashlib.sha256(MODELO_BASE.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory() as carpeta:
            raiz=Path(carpeta);datos=raiz/'datos';partidas=datos/'partidas';modelos=raiz/'modelos'
            partidas.mkdir(parents=True)
            archivo=partidas/'prueba.json'
            archivo.write_text(json.dumps(dict(juego='shithead',reglas='blocked-faceup-v8',semilla=85,variante='auto_four',movimientos=mov)))
            valores=dict(DATOS=datos,PARTIDAS=partidas,MODELOS=modelos,ACTIVO=datos/'activo.json',ESTADO=datos/'aprendizaje.json')
            with patch.multiple(modulo,**valores),contextlib.redirect_stdout(io.StringIO()):
                modulo.aprender()
                estado=modulo.estado()
                self.assertEqual(estado['estado'],'listo')
                self.assertEqual(estado['modelo_anterior'],'estratega_v1')
                self.assertEqual(modulo.activo()['family'],'inventory')
                self.assertEqual(modulo.Red(modelos/estado['modelo']).parametros[0].shape[0],78)
                self.assertEqual(estado['partidas_humanas'],1)
                self.assertEqual(estado['ejemplos_humanos'],len(mov))
                self.assertEqual(modulo.activo()['procesadas'],[modulo.huella(archivo)])
                archivos_antes=set(modelos.iterdir())
                modulo.aprender()
                self.assertEqual(archivos_antes,set(modelos.iterdir()))
                self.assertTrue((modelos/estado['modelo']).exists())
        self.assertEqual(hash_antes,hashlib.sha256(MODELO_BASE.read_bytes()).hexdigest())


if __name__=='__main__':unittest.main()
