import unittest
import numpy as np
from .test_rules import escenario,id_carta
from .rules import Partida
from .network import basico,entradas
from .dataset import ejemplos_partida
from .bridge import procesar

class ThreeCopyTest(unittest.TestCase):
    def test_three_on_eight_keeps_turn_in_copy_mode_only(self):
        for variant in ('classic','auto_four'):
            for mode in ('transparent','copy_effect'):
                p=escenario([id_carta(3),id_carta(9)],[id_carta(8)])
                p.variante=variant;p.three_mode=mode;p.monton_jugadores=[0]
                p.jugar(dict(tipo='jugar',cartas=[id_carta(3)]))
                self.assertEqual(p.turno,0 if mode=='copy_effect' else 1)

    def test_copied_eight_without_continuation_collects_own_pile(self):
        p=escenario([id_carta(3),id_carta(6)],[id_carta(8)])
        p.three_mode='copy_effect'
        p.jugar(dict(tipo='jugar',cartas=[id_carta(3)]))
        self.assertEqual(p.turno,1);self.assertFalse(p.monton)
        self.assertEqual(set(p.manos[0]),{id_carta(3),id_carta(6),id_carta(8)})
        self.assertEqual(p.automatic_pickups[-1]['player'],0)

    def test_eight_and_three_threes_do_not_burn(self):
        threes=[id_carta(3,s) for s in ('corazones','diamantes','treboles')]
        for variant in ('classic','auto_four'):
            p=escenario([threes[2],id_carta(9)],[id_carta(8)]+threes[:2])
            p.three_mode='copy_effect';p.variante=variant;p.monton_jugadores=[0,0,0]
            view=p.observar(0);action=dict(tipo='jugar',cartas=[threes[2]])
            self.assertEqual(entradas(view,action)[19],0)
            self.assertAlmostEqual(float(entradas(view,action)[15]),8/14,places=6)
            p.jugar(action)
            self.assertEqual(len(p.monton),4);self.assertFalse(p.quemadas)
            self.assertEqual(p.turno,0)

    def test_four_printed_threes_still_burn(self):
        cs=[id_carta(3,s) for s in ('corazones','diamantes','treboles','picas')]
        for variant in ('classic','auto_four'):
            p=escenario([cs[3],id_carta(9)],cs[:3])
            p.three_mode='copy_effect';p.variante=variant;p.monton_jugadores=[0,1,1]
            p.jugar(dict(tipo='jugar',cartas=[cs[3]]))
            self.assertFalse(p.monton);self.assertEqual(p.turno,0)

    def test_copy_two_seven_empty_and_last_card(self):
        for previous in (None,2,7):
            p=escenario([id_carta(3),id_carta(9)],[] if previous is None else [id_carta(previous)])
            p.three_mode='copy_effect';p.jugar(dict(tipo='jugar',cartas=[id_carta(3)]))
            self.assertTrue(p.supera(id_carta(7)))
            self.assertEqual(p.supera(id_carta(8)),previous!=7)
        p=escenario([id_carta(3)],[id_carta(8)])
        p.three_mode='copy_effect';p.jugar(dict(tipo='jugar',cartas=[id_carta(3)]))
        self.assertEqual(p.ganador,0)

    def test_blind_three_repeats_eight_after_reveal(self):
        p=escenario([],[id_carta(8)],ocultas=[id_carta(3),id_carta(9),None])
        p.three_mode='copy_effect'
        p.jugar(dict(tipo='ciega',indice=0))
        self.assertEqual(p.turno,0)
        self.assertEqual(p.legales(),[dict(tipo='ciega',indice=1)])

    def test_replay_and_training_keep_three_mode(self):
        p=Partida(85,three_mode='copy_effect');moves=[]
        for _ in range(1200):
            a=basico(p.observar(p.turno));moves.append(a);p.jugar(a);p.comprobar_cartas()
            if p.terminada:break
        self.assertTrue(p.terminada)
        x,y=ejemplos_partida(85,moves,three_mode='copy_effect')
        self.assertTrue(np.isfinite(x).all());self.assertTrue(np.isfinite(y).all())
        result=procesar(dict(semilla=85,three_mode='copy_effect',movimientos=moves),guardar=False)
        self.assertTrue(result['terminada']);self.assertEqual(result['ganador'],p.ganador)
        self.assertEqual(result['three_mode'],'copy_effect')

if __name__=='__main__':unittest.main()
