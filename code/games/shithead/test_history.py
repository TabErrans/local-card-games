import tempfile, unittest
from engine import serialization as json
from pathlib import Path
from unittest.mock import patch
from . import history
from .rules import Game,RULES
from .network import basic

class HistoryTest(unittest.TestCase):
    def test_capacity_presets_and_persistence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            with patch.multiple(history,ROOT=root,CONFIG=root/'settings.json'):
                self.assertEqual(history.status()['capacity'],'medium')
                for name,limit in [('low',10),('medium',100),('high',500)]:
                    state=history.configure(name)
                    self.assertEqual(state['capacity'],name)
                    self.assertEqual(state['limit_mib'],limit)
                    self.assertEqual(history.status()['limit_mib'],limit)
                with self.assertRaises(ValueError):history.configure('invalid')
                history.configure(37)
                self.assertEqual(history.status()['capacity'],'custom')

    def test_limit_no_deletion_duplicate_and_replay_metadata(self):
        p=Game(85);moves=[]
        for _ in range(1200):
            a=basic(p.observe(p.turn));moves.append(a);p.play(a)
            if p.finished:break
        record=dict(seed=85,moves=moves,rules=RULES)
        enriched=history.enrich(record,Game)
        self.assertEqual(len(enriched['actions']),len(moves))
        self.assertEqual([a['player'] for a in enriched['actions'][:2]],[0,1])
        self.assertTrue(enriched['completed'])
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            with patch.multiple(history,ROOT=root,CONFIG=root/'settings.json'):
                history.configure(1)
                matches=root/'v6/matches'
                saved=history.save(enriched,matches);self.assertTrue(saved['new'])
                before=(matches/'partida-85.json').read_bytes()
                self.assertFalse(history.save(enriched,matches)['new'])
                huge=dict(enriched,seed=86,extra='x'*1048576)
                self.assertFalse(history.save(huge,matches)['saved'])
                self.assertEqual((matches/'partida-85.json').read_bytes(),before)
                self.assertEqual(history.status()['matches'],1)
                self.assertFalse((matches/'partida-86.json').exists())
                with self.assertRaises(ValueError):history.configure(0)

if __name__=='__main__':unittest.main()
