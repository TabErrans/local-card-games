import unittest
import numpy as np
from .rules import Partida
from .network import entradas,Red,basico
from .dataset import ejemplos_partida
from .bridge import procesar


class SetupTest(unittest.TestCase):
    def test_setup_choices_and_card_conservation(self):
        for tipo in ['francesa','espanola','espanola48']:
            p=Partida(3,tipo);ocultas=[fila[:] for fila in p.ocultas];mazo=p.mazo[:]
            self.assertEqual(p.turno,0)
            self.assertEqual(len(p.legales()),20)
            mano=p.manos[0][:];visible=p.visibles[0][:]
            elegidas=sorted([mano[0],visible[1],visible[2]])
            accion=dict(tipo='preparar',visibles=elegidas)
            p.jugar(accion)
            self.assertIn(mano[0],p.visibles[0]);self.assertIn(visible[0],p.manos[0])
            self.assertTrue(p.preparando);self.assertEqual(p.turno,1)
            p.jugar(basico(p.observar(1)))
            self.assertFalse(p.preparando);self.assertEqual(p.turno,p.start_info['winner'])
            self.assertEqual(p.ocultas,ocultas);self.assertEqual(p.mazo,mazo)
            p.comprobar_cartas()
            antes=repr(p.__dict__)
            with self.assertRaises(ValueError):p.jugar(accion)
            self.assertEqual(antes,repr(p.__dict__))

    def test_cannot_choose_hidden_or_duplicate_cards(self):
        p=Partida(2);antes=repr(p.__dict__)
        for cartas in [[p.manos[0][0]]*3,[p.manos[0][0],p.manos[0][1],p.ocultas[0][0]]]:
            with self.assertRaises(ValueError):p.jugar(dict(tipo='preparar',visibles=sorted(cartas)))
        self.assertEqual(antes,repr(p.__dict__))

    def test_setup_feature_depends_on_selected_visible_cards(self):
        p=Partida(3);v=p.observar(0)
        x=entradas(v,v['legales'][0]);y=entradas(v,v['legales'][-1])
        self.assertEqual(x.shape,(52,));self.assertEqual(x[24],1)
        self.assertFalse(np.array_equal(x[25:],y[25:]))
        self.assertAlmostEqual(float(x[25:38].sum()),1,places=5)
        self.assertAlmostEqual(float(x[38:51].sum()),1,places=5)
        self.assertIn(Red().elegir(v),v['legales'])

    def test_setup_is_replayed_and_becomes_training_data(self):
        p=Partida(85);acciones=[]
        for _ in range(1200):
            a=basico(p.observar(p.turno));acciones.append(a);p.jugar(a)
            if p.terminada:break
        self.assertTrue(p.terminada)
        self.assertEqual([a['tipo'] for a in acciones[:2]],['preparar','preparar'])
        x,y=ejemplos_partida(85,acciones)
        self.assertEqual(int(np.sum(x[:,24])),2)
        self.assertTrue(np.isfinite(y).all())
        estado=procesar(dict(semilla=85,movimientos=acciones),guardar=False)
        self.assertTrue(estado['terminada']);self.assertFalse(estado['preparando'])

    def test_old_game_can_still_be_loaded(self):
        s=procesar(dict(semilla=2,reglas='seven-eight-v2'),guardar=False)
        self.assertFalse(s['preparando'])
        self.assertNotEqual(s['legales'][0]['tipo'],'preparar')


if __name__=='__main__':unittest.main()
