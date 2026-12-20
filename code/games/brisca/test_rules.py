import random
import unittest
from games.brisca.rules import Carta, Figura, Palo, Partida, gana_segunda


class ReglasTest(unittest.TestCase):
    def test_puntos_y_fuerza(self):
        self.assertEqual(sum(f.puntos for f in Figura) * 4, 120)
        self.assertTrue(gana_segunda(Carta(Palo.OROS, Figura.TRES), Carta(Palo.OROS, Figura.AS), Palo.COPAS))
        self.assertTrue(gana_segunda(Carta(Palo.OROS, Figura.AS), Carta(Palo.COPAS, Figura.DOS), Palo.COPAS))
        self.assertFalse(gana_segunda(Carta(Palo.OROS, Figura.DOS), Carta(Palo.BASTOS, Figura.AS), Palo.COPAS))

    def test_jugadas_invalidas_no_mutan(self):
        p = Partida(42)
        antes = p.observar(0)
        with self.assertRaises(ValueError):
            p.jugar(1, p.observar(1).mano[0])
        with self.assertRaises(ValueError):
            p.jugar(0, p.observar(1).mano[0])
        self.assertEqual(p.observar(0), antes)

    def test_partidas_completas(self):
        for semilla in range(100):
            p = Partida(semilla)
            rng = random.Random(semilla)
            jugadas = []
            while not p.terminada:
                turno = p.turno
                vista = p.observar(turno)
                carta = rng.choice(vista.mano)
                jugadas.append(carta)
                otra_mano = p.observar(1 - turno).mano
                baza = p.jugar(turno, carta)
                if baza is not None:
                    self.assertEqual(p.turno, baza.ganador)
                    if vista.cartas_por_robar:
                        self.assertEqual(len(p.observar(turno).mano), len(vista.mano))
                        self.assertEqual(len(p.observar(1-turno).mano), len(otra_mano)+1)
            self.assertEqual(len(jugadas), 40)
            self.assertEqual(len(set(jugadas)), 40)
            self.assertEqual(sum(p.puntos), 120)
            self.assertEqual(len(p.observar(0).historial), 20)
            self.assertEqual(p.observar(0).cartas_por_robar, 0)
            with self.assertRaises(ValueError):
                p.jugar(0, jugadas[0])

    def test_semilla_reproducible(self):
        self.assertEqual(Partida(42).observar(0), Partida(42).observar(0))


if __name__ == '__main__':
    unittest.main()
