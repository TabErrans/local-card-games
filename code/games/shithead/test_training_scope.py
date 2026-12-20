import json,tempfile,unittest,contextlib,io
from pathlib import Path
from unittest.mock import patch
from . import learning as l
from .rules import Partida,RULES
from .network import basico

class TrainingScopeTest(unittest.TestCase):
    def test_only_root_and_descendants_are_selected_without_deleting_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);data=root/'data';matches=data/'matches';models=root/'models'
            matches.mkdir(parents=True);models.mkdir()
            (models/'aprendido-child.json').write_text(json.dumps({'modelo_anterior':'estratega_v1'}))
            (models/'aprendido-grandchild.json').write_text(json.dumps({'modelo_anterior':'aprendido-child.npz'}))
            (data/'active.json').write_text(json.dumps(dict(family='inventory',modelo='estratega_v1',training_scope={'root_model':'estratega_v1'})))
            for i,name in enumerate(['inicial','estratega_v1','aprendido-child.npz','aprendido-grandchild.npz','aprendido-missing.npz']):
                (matches/f'{i}.json').write_text(json.dumps(dict(juego='shithead',modelo=name)))
            before={p.name:p.read_bytes() for p in matches.iterdir()}
            with patch.multiple(l,DATOS=data,PARTIDAS=matches,MODELOS=models,ACTIVO=data/'active.json'):
                self.assertEqual([p.name for p in l.training_files()],['1.json','2.json','3.json'])
                self.assertEqual(len(l.all_training_files()),5)
            self.assertEqual(before,{p.name:p.read_bytes() for p in matches.iterdir()})

    def test_incremental_learning_uses_only_selected_human_examples(self):
        g=Partida(85,variante='auto_four');moves=[]
        while not g.terminada and len(moves)<1200:
            a=basico(g.observar(g.turno));moves.append(a);g.jugar(a)
        self.assertTrue(g.terminada)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);data=root/'data';matches=data/'matches';matches.mkdir(parents=True)
            (matches/'new.json').write_text(json.dumps(dict(juego='shithead',reglas=RULES,semilla=85,variante='auto_four',modelo='estratega_v1',movimientos=moves)))
            (matches/'old.json').write_text(json.dumps(dict(juego='shithead',reglas=RULES,semilla=3,modelo='inicial',movimientos=[])))
            scope={'root_model':'estratega_v1','id':'test'}
            (data/'active.json').write_text(json.dumps(dict(modelo='estratega_v1',family='inventory',objective='terminal_draw_01',human_only=True,training_scope=scope,procesadas=[])))
            with patch.multiple(l,DATOS=data,PARTIDAS=matches,MODELOS=root/'models',ACTIVO=data/'active.json',ESTADO=data/'status.json'),patch.object(l,'ajustar',wraps=l.ajustar) as fit,contextlib.redirect_stdout(io.StringIO()):
                l.aprender()
                self.assertEqual(len(fit.call_args.args[1]),len(moves))
                self.assertEqual(l.estado()['partidas_humanas'],1)
                self.assertEqual(l.activo()['training_scope'],scope)
                self.assertTrue(l.activo()['human_only'])
                self.assertTrue((matches/'old.json').exists())
