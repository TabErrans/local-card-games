import copy,unittest
import numpy as np
from .rules import Partida,RULES
from .network import Red
from .network_inventory import entradas
from .dataset import ejemplos_partida
from .bridge import procesar
from .history import enrich

class BlockClaimTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        g=Partida(1);net=Red();moves=[];second=None
        for _ in range(600):
            a=net.elegir(g.observar(g.turno));moves.append(a);g.jugar(a)
            if g.repetitions==2 and second is None:second=copy.deepcopy(g)
            if g.can_claim_block:break
            if g.terminada:raise AssertionError('Expected repetition fixture')
        assert g.can_claim_block
        cls.game=g;cls.moves=moves;cls.second=second

    def test_second_occurrence_cannot_be_claimed(self):
        g=copy.deepcopy(self.second);before=repr(g.__dict__)
        with self.assertRaises(ValueError):g.jugar(dict(tipo='bloqueo'))
        self.assertEqual(before,repr(g.__dict__))
        self.assertFalse(g.terminada)

    def test_claim_has_no_winner_and_replays_into_history(self):
        result=procesar(dict(accion='bloqueo',reglas=RULES,semilla=1,movimientos=self.moves),guardar=False)
        self.assertTrue(result['terminada'] and result['bloqueada'])
        self.assertIsNone(result['ganador']);self.assertFalse(result['legales'])
        self.assertFalse(result['can_claim_block'])
        replay=procesar(dict(semilla=1,movimientos=result['movimientos']),guardar=False)
        self.assertTrue(replay['bloqueada'])
        record=enrich(dict(semilla=1,movimientos=result['movimientos'],ganador=None,resultado='bloqueo'),Partida)
        self.assertTrue(record['completed'] and record['training_eligible'])
        self.assertEqual(record['resultado'],'bloqueo')

    def test_play_can_continue_instead(self):
        g=copy.deepcopy(self.game)
        self.assertFalse(g.terminada)
        g.jugar(Red().elegir(g.observar(g.turno)))
        self.assertFalse(g.bloqueada)

    def test_draw_training_is_negative_point_one_for_both_sides(self):
        moves=self.moves+[dict(tipo='bloqueo')]
        x,y=ejemplos_partida(1,moves,encoder=entradas,objective='terminal_draw_01')
        self.assertEqual(len(x),len(self.moves))
        self.assertTrue(np.all(y<0));self.assertTrue(np.all(y>=-.100001))
        self.assertEqual(int(np.isclose(y,-.1).sum()),2)

    def test_full_state_distinguishes_turn_and_card_locations(self):
        g=copy.deepcopy(self.game);key=g.position_key()
        g.turno=1-g.turno;self.assertNotEqual(key,g.position_key())
        g=Partida(20);key=g.position_key()
        g.ocultas[0][0],g.ocultas[1][0]=g.ocultas[1][0],g.ocultas[0][0]
        self.assertNotEqual(key,g.position_key())
