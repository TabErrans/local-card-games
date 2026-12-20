import random
import unittest
import numpy as np
from .rules import Partida, rango
from .test_rules import id_carta
from .network import Red, basico, aleatorio, entradas
from .dataset import ejemplos_partida
from .bridge import procesar


def four(rank):return [id_carta(rank,s) for s in ('corazones','diamantes','treboles','picas')]


def scenario(variant='auto_four'):
    p=Partida(2,variante=variant)
    p.preparadas=[True,True];p.turno=0;p.mazo=[]
    p.manos=[[id_carta(9)],[id_carta(9,'picas')]]
    p.visibles=[[],[]];p.ocultas=[[None]*3,[None]*3]
    return p


class FourTest(unittest.TestCase):
    def test_all_partitions_across_players_burn(self):
        for variant in ('classic','auto_four'):
            for pattern in ((1,3),(2,2),(3,1),(1,2,1),(1,1,1,1)):
                p=scenario(variant);cards=four(6);offset=0;actions=[]
                for i,n in enumerate(pattern):
                    group=cards[offset:offset+n];offset+=n
                    p.manos[i%2].extend(group)
                    actions.append(dict(tipo='jugar',cartas=sorted(group)))
                for i,action in enumerate(actions):
                    self.assertEqual(p.turno,i%2)
                    p.jugar(action)
                    self.assertEqual(not p.monton,i==len(actions)-1)
                self.assertEqual(set(p.quemadas),set(cards))
                self.assertEqual(p.turno,(len(actions)-1)%2)

    def test_four_is_not_wildcard(self):
        p=scenario('classic');cards=four(6)
        p.manos[0]+=cards;p.monton=[id_carta(9,'diamantes')]
        a=dict(tipo='jugar',cartas=sorted(cards));before=repr(p.__dict__)
        with self.assertRaises(ValueError):p.jugar(a)
        self.assertEqual(before,repr(p.__dict__))
        p.monton=[id_carta(7)]
        p.jugar(a)
        self.assertFalse(p.monton)
        for variant in ('classic','auto_four'):
            p=scenario(variant);p.manos[0]+=cards[:2];p.monton=[id_carta(9,'diamantes')]
            with self.assertRaises(ValueError):p.jugar(dict(tipo='jugar',cartas=cards[:2]))

    def test_automatic_removal_neither_burns_nor_uses_turn(self):
        p=scenario();cards=four(6);p.manos[0]+=cards
        p.monton=[id_carta(9,'diamantes')];p.monton_jugadores=[1]
        p.retirar_cuartetos(0)
        self.assertEqual(p.turno,0)
        self.assertEqual(p.monton,[id_carta(9,'diamantes')])
        self.assertEqual(set(p.quemadas),set(cards))
        self.assertEqual(p.manos[0],[id_carta(9)])
        self.assertEqual(len(p.descartes),1)

    def test_collecting_completes_four_and_records_it(self):
        p=scenario();cards=four(6);p.manos[0]+=cards[:3]
        p.monton=[cards[3],id_carta(1)];p.monton_jugadores=[1,1]
        p.jugar(dict(tipo='recoger'))
        self.assertEqual(p.manos[0],[id_carta(9),id_carta(1)])
        self.assertEqual(set(p.quemadas),set(cards))
        self.assertEqual(p.turno,1)
        self.assertEqual(p.descartes[0]['paso'],1)

    def test_forced_pickup_removes_four_but_keeps_other_cards(self):
        p=scenario();cards=four(6);p.manos[0]=cards[:3]
        p.monton=cards[3:]+[id_carta(1)];p.monton_jugadores=[1,1]
        p.jugar(dict(tipo='recoger'))
        self.assertIsNone(p.ganador)
        self.assertEqual(p.manos[0],[id_carta(1)])

    def test_four_eights_from_same_player_do_not_burn(self):
        p=scenario();cards=four(8)
        p.monton=cards[:3];p.monton_jugadores=[0]*3
        p.manos[0].append(cards[3])
        p.jugar(dict(tipo='jugar',cartas=cards[3:]))
        self.assertEqual(p.monton,cards)
        self.assertEqual(p.turno,0)
        self.assertFalse(p.quemadas)

    def test_model_knows_variant(self):
        p=Partida(42);q=Partida(42,variante='auto_four')
        x=entradas(p.observar(0),p.legales()[0]);y=entradas(q.observar(0),q.legales()[0])
        self.assertEqual(x.shape,(52,));np.testing.assert_equal(x[:-1],y[:-1])
        self.assertEqual(x[-1],0);self.assertEqual(y[-1],1)

    def test_replay_training_and_card_conservation(self):
        rng=random.Random(44);complete=0;discarded=0
        for seed in range(40):
            deck=['francesa','espanola','espanola48'][seed%3]
            p=Partida(seed,deck,'auto_four');moves=[]
            for _ in range(1200):
                action=aleatorio(p.observar(p.turno),rng)
                moves.append(action);p.jugar(action);p.comprobar_cartas()
                for hand in p.manos:
                    self.assertFalse(any(sum(rango(c)==rango(d) for d in hand)==4 for c in hand))
                self.assertEqual(len(p.monton),len(p.monton_jugadores))
                if p.terminada:break
            discarded+=len(p.descartes)
            if not p.terminada:continue
            complete+=1
            x,y=ejemplos_partida(seed,moves,deck,'auto_four')
            self.assertTrue(np.all(x[:,-1]==1));self.assertTrue(np.isfinite(y).all())
            state=procesar(dict(semilla=seed,baraja=deck,variante='auto_four',movimientos=moves),guardar=False)
            self.assertEqual(state['ganador'],p.ganador)
            self.assertEqual(state['descartes'],p.descartes)
        self.assertGreater(complete,30);self.assertGreater(discarded,0)

    def test_old_model_and_rules_replay(self):
        state=procesar(dict(semilla=42,reglas='transparent-start-v4'),guardar=False)
        moves=[state['legales'][0]]
        state=procesar(dict(semilla=42,reglas='transparent-start-v4',movimientos=moves,accion='agente'),guardar=False)
        self.assertEqual(len(state['movimientos']),2)


if __name__=='__main__':unittest.main()
