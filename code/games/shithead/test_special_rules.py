import unittest
from .rules import Partida
from .rules_v1 import Partida as PreviousGame
from .test_rules import id_carta,escenario


class SpecialRulesTest(unittest.TestCase):
    def test_seven_is_inclusive_and_keeps_special_cards(self):
        p=escenario([id_carta(6)],[id_carta(7)])
        for rank in [2,3,4,5,6,7,10]:self.assertTrue(p.supera(id_carta(rank)))
        for rank in [8,9,11,12,13,1]:self.assertFalse(p.supera(id_carta(rank)))

    def test_wildcards_are_always_legal_in_both_variants(self):
        for variant in ('classic','auto_four'):
            for previous in range(1,14):
                for special in (2,3,10):
                    c=id_carta(special)
                    p=escenario([c,id_carta(5)],[id_carta(previous,'picas')])
                    p.variante=variant;p.monton_jugadores=[1]
                    action=dict(tipo='jugar',cartas=[c])
                    self.assertIn(action,p.legales())
                    p.jugar(action)
                    if special==10:
                        self.assertFalse(p.monton)
                        self.assertEqual(p.turno,0)

    def test_sevens_combine_and_transparent_three_keeps_limit(self):
        for variant in ('classic','auto_four'):
            cards=[id_carta(7,s) for s in ('corazones','diamantes','treboles','picas')]
            p=escenario(cards[1:]+[id_carta(5)],cards[:1])
            p.variante=variant;p.monton_jugadores=[1]
            p.jugar(dict(tipo='jugar',cartas=sorted(cards[1:])))
            self.assertFalse(p.monton)
            self.assertEqual(p.turno,0)
            p=escenario([cards[1],id_carta(5)],[cards[0],id_carta(3)])
            p.variante=variant;p.monton_jugadores=[1,0]
            self.assertTrue(p.supera(cards[1]))
            self.assertFalse(p.supera(id_carta(8)))

    def test_eight_requires_same_player_to_continue(self):
        eight=id_carta(8);nine=id_carta(9)
        p=escenario([eight,nine,id_carta(6)],[id_carta(4)])
        p.jugar(dict(tipo='jugar',cartas=[eight]))
        self.assertEqual(p.turno,0)
        self.assertIn(dict(tipo='jugar',cartas=[nine]),p.legales())
        p.jugar(dict(tipo='jugar',cartas=[nine]))
        self.assertEqual(p.turno,1)

    def test_two_sixes_eight_collects_the_pile(self):
        eight=id_carta(8);six=id_carta(6);other_six=id_carta(6,'picas');four=id_carta(4)
        p=escenario([six,other_six,eight],[four])
        p.jugar(dict(tipo='jugar',cartas=[eight]))
        self.assertFalse(p.monton)
        self.assertEqual(set(p.manos[0]),{six,other_six,eight,four})
        self.assertEqual(p.turno,1)

    def test_draw_precedes_eight_continuation(self):
        eight=id_carta(8);queen=id_carta(12)
        p=escenario([id_carta(6),id_carta(6,'picas'),eight],[id_carta(4)])
        p.mazo=[queen]
        p.jugar(dict(tipo='jugar',cartas=[eight]))
        self.assertEqual(p.turno,0)
        self.assertIn(queen,p.manos[0])
        self.assertTrue(p.monton)

    def test_four_eights_burn_without_collecting(self):
        eights=[id_carta(8,s) for s in ['corazones','diamantes','treboles','picas']]
        p=escenario([eights[3],id_carta(6)],eights[:3])
        p.jugar(dict(tipo='jugar',cartas=[eights[3]]))
        self.assertFalse(p.monton)
        self.assertEqual(p.quemadas,eights)
        self.assertEqual(p.turno,0)

    def test_last_eight_wins(self):
        eight=id_carta(8)
        p=escenario([eight],[])
        p.jugar(dict(tipo='jugar',cartas=[eight]))
        self.assertEqual(p.ganador,0)

    def test_previous_rules_remain_available(self):
        p=PreviousGame(2);p.monton=[id_carta(7)]
        self.assertTrue(p.supera(id_carta(8)))
        self.assertFalse(p.supera(id_carta(6)))


if __name__=='__main__':unittest.main()
