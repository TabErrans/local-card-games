import unittest
from decks.deck import baraja


class BarajasTest(unittest.TestCase):
    def test_composicion(self):
        for tipo, completa, total in [('espanola', False, 40), ('espanola', True, 48), ('francesa', False, 52)]:
            cartas = baraja(tipo, incluir_ochos_y_nueves=completa)
            self.assertEqual(len(cartas), total)
            self.assertEqual(len(set(cartas)), total)
            self.assertEqual(len({c.palo for c in cartas}), 4)
        self.assertNotIn(8, {c.valor for c in baraja()})

    def test_independencia_y_mezcla(self):
        original = baraja()
        otra = baraja()
        otra.pop()
        self.assertEqual(len(original), 40)
        mezclada = baraja(mezclar=True, semilla=42)
        self.assertEqual(set(mezclada), set(original))
        self.assertEqual(mezclada, baraja(mezclar=True, semilla=42))
        self.assertNotEqual(mezclada, original)

    def test_tipo_invalido(self):
        with self.assertRaises(ValueError):
            baraja('desconocida')
