import unittest
from .policy_save_three import candidates
from .test_rules import scenario,card_id

class SaveThreeTest(unittest.TestCase):
    def view(self,ranks,pile=5):
        return scenario([card_id(r) for r in ranks],[card_id(pile,'spades')]).observe(0)

    def test_only_blocks_three_on_five_when_alternatives_exist(self):
        view=self.view([3,6])
        self.assertEqual(candidates(view),[dict(kind='play',cards=[card_id(6)])])
        for rank in [6,7,8,14]:
            v=self.view([3,6],1 if rank==14 else rank)
            self.assertEqual(candidates(v),v['legal_actions'])

    def test_exception_requires_both_two_and_ten(self):
        v=self.view([2,10,3]);self.assertEqual(candidates(v),v['legal_actions'])
        for hand in ([2,3],[10,3]):
            self.assertNotIn(dict(kind='play',cards=[card_id(3)]),candidates(self.view(hand)))

    def test_mandatory_three_is_still_legal(self):
        v=self.view([3,4]);self.assertEqual(candidates(v),v['legal_actions'])
