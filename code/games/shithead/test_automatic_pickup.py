import unittest
from .test_rules import escenario,id_carta

class AutomaticPickupTest(unittest.TestCase):
    def test_cannot_pick_up_with_a_valid_card(self):
        for variant in ('classic','auto_four'):
            for rank in (2,3,7,10):
                p=escenario([id_carta(rank),id_carta(4)],[id_carta(7,'picas')])
                p.variante=variant;p.monton_jugadores=[1]
                before=repr(p.__dict__)
                with self.assertRaises(ValueError):p.jugar(dict(tipo='recoger'))
                self.assertEqual(before,repr(p.__dict__))

    def test_opponent_without_valid_card_picks_up_and_passes(self):
        for variant in ('classic','auto_four'):
            nine=id_carta(9);six=id_carta(6)
            p=escenario([nine,id_carta(4)],[])
            p.variante=variant;p.manos[1]=[six]
            p.jugar(dict(tipo='jugar',cartas=[nine]))
            self.assertEqual(p.turno,0)
            self.assertFalse(p.monton)
            self.assertEqual(set(p.manos[1]),{six,nine})
            self.assertEqual(p.automatic_pickups[0]['player'],1)
            from .inspection import inspect_pickup
            event=p.automatic_pickups[0]
            self.assertEqual(event['hand'],[six])
            self.assertEqual(event['pile'],[nine])
            report=inspect_pickup(event,0)
            self.assertTrue(report['automatic'])
            self.assertIsNone(report['options'][0]['score'])
            self.assertEqual(report['effective_rank'],9)

    def test_face_up_pickup_preserves_blocked_cards(self):
        p=escenario([id_carta(9),id_carta(4)],[])
        p.manos[1]=[];p.visibles[1]=[id_carta(6),id_carta(5)]
        p.jugar(dict(tipo='jugar',cartas=[id_carta(9)]))
        self.assertEqual(p.turno,0)
        self.assertEqual(p.visibles[1],[id_carta(6),id_carta(5)])
        self.assertEqual(p.manos[1],[id_carta(9)])

    def test_hidden_card_is_not_inspected_before_revealing(self):
        p=escenario([id_carta(9),id_carta(5)],[])
        p.manos[1]=[];p.ocultas[1]=[id_carta(4),None,None]
        p.jugar(dict(tipo='jugar',cartas=[id_carta(9)]))
        self.assertEqual(p.turno,1)
        self.assertFalse(p.automatic_pickups)
        self.assertEqual(p.legales(),[dict(tipo='ciega',indice=0)])
        p.jugar(dict(tipo='ciega',indice=0))
        self.assertFalse(p.monton)
        self.assertEqual(set(p.manos[1]),{id_carta(4),id_carta(9)})
        self.assertEqual(p.turno,0)

if __name__=='__main__':unittest.main()
