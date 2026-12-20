import json
from pathlib import Path
import random
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from .rules import Partida,CARTAS,rango
from .network import basico,aleatorio,Red,entradas,MODELO_BASE
from .dataset import ejemplos_partida
from .bridge import procesar


def id_carta(valor,palo='corazones'):
    return next(i for i,c in enumerate(CARTAS) if c.valor==valor and c.palo==palo)


def escenario(mano,monton,visibles=None,ocultas=None):
    p=Partida(2);p.preparadas=[True,True];p.turno=0;p.mazo=[];p.manos=[mano,[id_carta(2,'picas')]]
    p.visibles=[visibles or [],[]];p.ocultas=[ocultas or [None,None,None],[None,None,None]]
    p.monton=monton;p.quemadas=[]
    return p


class MotorTest(unittest.TestCase):
    def test_barajas_espanolas(self):
        for tipo,total in [('francesa',52),('espanola',40),('espanola48',48)]:
            p=Partida(2,tipo)
            self.assertEqual(len(p.cartas_iniciales),total)
            p.comprobar_cartas()
            self.assertEqual(p.observar(0)['tipo'],tipo)
            if tipo!='francesa':
                self.assertTrue(all(CARTAS[c].tipo=='espanola' for c in p.cartas_iniciales))
                sota=next(c for c in p.cartas_iniciales if CARTAS[c].valor==10)
                self.assertEqual(rango(sota),10)
                p.preparadas=[True,True];p.turno=0;p.mazo=[];p.manos[0]=[sota];p.monton=[]
                p.jugar(dict(tipo='jugar',cartas=[sota]))
                self.assertFalse(p.monton)
                self.assertEqual(p.turno,0)

    def test_invalida_no_muta(self):
        p=Partida(2);antes=repr(p.__dict__)
        with self.assertRaises(ValueError):p.jugar(dict(tipo='jugar',cartas=[999]))
        self.assertEqual(antes,repr(p.__dict__))

    def test_dos_y_diez_sobre_as(self):
        for valor in [2,10]:
            c=id_carta(valor);p=escenario([c,id_carta(4)],[id_carta(1)])
            p.jugar(dict(tipo='jugar',cartas=[c]))
            if valor==10:
                self.assertEqual(p.monton,[]);self.assertEqual(p.turno,0)
            else:
                self.assertEqual(p.turno,1);self.assertTrue(p.supera(id_carta(3)))

    def test_cuatro_iguales_queman(self):
        cs=[i for i,c in enumerate(CARTAS) if c.valor==6]
        p=escenario([cs[3],id_carta(4)],cs[:3])
        p.jugar(dict(tipo='jugar',cartas=[cs[3]]))
        self.assertFalse(p.monton);self.assertEqual(p.turno,0);self.assertEqual(len(p.quemadas),4)

    def test_oculta_invalida_no_gana(self):
        c=id_carta(4);p=escenario([],[id_carta(1)],ocultas=[c,None,None])
        p.jugar(dict(tipo='ciega',indice=0))
        self.assertFalse(p.terminada);self.assertEqual(len(p.manos[0]),2)
        self.assertFalse(p.monton);self.assertEqual(p.turno,1)

    def test_recoger_visible_y_fases(self):
        c=id_carta(4);p=escenario([],[id_carta(1)],visibles=[c,id_carta(5)])
        self.assertEqual(p.fase(0),'visibles')
        p.jugar(dict(tipo='recoger'))
        self.assertNotIn(c,p.manos[0]);self.assertIn(c,p.visibles[0])
        self.assertEqual(p.fase(0),'mano')

    def test_informacion_oculta(self):
        p=Partida(2);vista=p.observar(0)
        p.ocultas[0][0],p.ocultas[1][0]=p.ocultas[1][0],p.ocultas[0][0]
        p.manos[1][0],p.mazo[0]=p.mazo[0],p.manos[1][0]
        self.assertEqual(vista,p.observar(0))
        a=vista['legales'][0]
        np.testing.assert_array_equal(entradas(vista,a),entradas(p.observar(0),a))

    def test_partidas_completas_y_conservacion(self):
        rng=random.Random(44);red=Red();terminadas=0
        for seed in range(60):
            p=Partida(seed)
            for _ in range(1000):
                v=p.observar(p.turno)
                a=(red.elegir(v) if p.turno==0 else basico(v)) if seed%3==0 else aleatorio(v,rng)
                p.jugar(a);p.comprobar_cartas()
                if p.terminada:break
            if p.terminada:
                terminadas+=1;self.assertEqual(p.restantes(p.ganador),0)
        self.assertGreater(terminadas,40)

    def test_ejemplos_de_partida_completa(self):
        p=Partida(85);mov=[]
        for _ in range(1000):
            a=basico(p.observar(p.turno));mov.append(a);p.jugar(a)
            if p.terminada:break
        self.assertTrue(p.terminada)
        x,y=ejemplos_partida(85,mov)
        self.assertEqual(x.shape,(len(mov),52));self.assertTrue(np.isfinite(y).all())
        with self.assertRaises(ValueError):ejemplos_partida(85,mov[:-1])

    def test_puente_no_revela_ocultas(self):
        s=procesar(dict(semilla=2),guardar=False)
        self.assertEqual(len(s['mano']),3)
        self.assertTrue(all(isinstance(x,bool) for fila in s['ocultas'] for x in fila))
        self.assertNotIn('mazo_cartas',s)
        a=s['legales'][0]
        s=procesar(dict(semilla=2,accion='jugar',jugada=a),guardar=False)
        self.assertEqual(len(s['movimientos']),1)


if __name__=='__main__':unittest.main()
