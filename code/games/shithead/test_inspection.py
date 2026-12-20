import unittest
from .rules import Partida, starting_key, RULES
from .network import Red, basico
from .inspection import inspect_game, inspect_decision, card_name
from .bridge import procesar
from .test_rules import id_carta, escenario


class InspectionTest(unittest.TestCase):
    def test_start_keys(self):
        key=lambda ranks: starting_key([id_carta(r) for r in ranks])
        self.assertLess(key([4,4,4]),key([4,4,5]))
        self.assertLess(key([4,4,5]),key([4,5,6]))
        self.assertLess(key([4,5,6]),key([5,2,3]))
        self.assertLess(key([1,1,1]),key([2,2,3]))

    def test_start_after_swaps_and_free_opening(self):
        for seed in range(40):
            p=Partida(seed)
            for _ in range(2):p.jugar(basico(p.observar(p.turno)))
            keys=[starting_key(m) for m in p.manos]
            if keys[0]!=keys[1]:self.assertEqual(p.turno,0 if keys[0]<keys[1] else 1)
            self.assertEqual(p.start_info['winner'],p.turno)
            for c in p.manos[p.turno]:
                self.assertIn(dict(tipo='jugar',cartas=[c]),p.legales())

    def test_equal_combinations_are_reproducible(self):
        results=[]
        for _ in range(2):
            p=Partida(7)
            p.manos=[[id_carta(r,s) for r in (4,5,6)] for s in ('corazones','picas')]
            for _ in range(2):
                p.jugar(dict(tipo='preparar',visibles=sorted(p.visibles[p.turno])))
            self.assertTrue(p.start_info['tie'])
            results.append(p.turno)
        self.assertEqual(*results)

    def test_three_copies_value_not_extra_turn(self):
        three=id_carta(3)
        for previous in (7,8,1):
            p=escenario([three,id_carta(5)],[id_carta(previous)])
            p.jugar(dict(tipo='jugar',cartas=[three]))
            self.assertEqual(p.turno,1)
            self.assertEqual(p.valor_monton(),14 if previous==1 else previous)
            self.assertEqual(p.supera(id_carta(6)),previous==7)
            self.assertTrue(p.supera(id_carta(3,'picas')))
        for pile in ([],[id_carta(2)],[id_carta(3,'picas')]):
            p=escenario([three,id_carta(5)],pile)
            p.jugar(dict(tipo='jugar',cartas=[three]))
            self.assertTrue(p.supera(id_carta(4)))

    def test_transparent_chain_and_physical_four(self):
        threes=[id_carta(3,s) for s in ('corazones','picas','treboles','diamantes')]
        p=escenario([threes[2],id_carta(5)],[id_carta(1)]+threes[:2])
        p.jugar(dict(tipo='jugar',cartas=[threes[2]]))
        self.assertEqual(p.valor_monton(),14)
        self.assertTrue(p.monton)
        p=escenario([threes[3],id_carta(5)],threes[:3])
        p.jugar(dict(tipo='jugar',cartas=[threes[3]]))
        self.assertFalse(p.monton)
        self.assertEqual(p.turno,0)

    def test_report_matches_real_policy_without_mutating_game(self):
        p=Partida(20);network=Red();moves=[]
        for _ in range(12):
            action=network.elegir(p.observar(p.turno))
            if p.turno==1:
                before=repr(p.__dict__)
                decision=inspect_decision(p,network,len(moves),action)
                selected=next(r for r in decision['options'] if r['selected'])
                self.assertEqual(selected['action'],action)
                self.assertTrue(selected['played'])
                self.assertEqual(before,repr(p.__dict__))
            moves.append(action);p.jugar(action)
        report=inspect_game(Partida,20,'francesa',moves,network,'inicial',RULES)
        self.assertEqual(report['current'],[[card_name(c) for c in m] for m in p.manos])
        self.assertEqual(report['start'],p.start_info)
        normal=procesar(dict(semilla=20,movimientos=moves),guardar=False)
        dev=procesar(dict(semilla=20,movimientos=moves,accion='developer'),guardar=False)
        self.assertEqual(dev,report)
        self.assertNotIn('current',normal)
        self.assertNotIn('ocultas',dev)
        self.assertNotIn('mazo',dev)


if __name__=='__main__':unittest.main()
