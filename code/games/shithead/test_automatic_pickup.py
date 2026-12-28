import unittest
from .test_rules import scenario,card_id
from .inspection import play_and_explain

class AutomaticPickupTest(unittest.TestCase):
    def test_king_causes_opponent_to_collect_and_actor_leads(self):
        for actor in (0, 1):
            king = card_id(13, 'spades')
            five = card_id(5, 'spades')
            four = card_id(4, 'clubs')
            game = scenario([], [five])
            game.turn = actor
            game.hands[actor] = [king, card_id(6)]
            game.hands[1-actor] = [four]
            event = play_and_explain(game, dict(kind='play', cards=[king]))
            self.assertEqual(event, dict(actor=actor, played=['K of spades'], size=2,
                                         collector=1-actor, revealed=False))
            self.assertEqual(game.turn, actor)
            self.assertCountEqual(game.hands[1-actor], [four, five, king])

    def test_ten_burn_and_failed_eight_are_distinct(self):
        for rank, collector in ((10, None), (8, 0)):
            game = scenario([card_id(rank), card_id(4)], [card_id(5)])
            event = play_and_explain(game, dict(kind='play', cards=[card_id(rank)]))
            self.assertEqual(event['collector'], collector)
            self.assertEqual(game.turn, int(rank == 8))

    def test_cannot_pick_up_with_a_valid_card(self):
        for variant in ('classic','auto_four'):
            for rank in (2,3,7,10):
                p=scenario([card_id(rank),card_id(4)],[card_id(7,'spades')])
                p.variant=variant;p.pile_owners=[1]
                before=repr(p.__dict__)
                with self.assertRaises(ValueError):p.play(dict(kind='pickup'))
                self.assertEqual(before,repr(p.__dict__))

    def test_opponent_without_valid_card_picks_up_and_passes(self):
        for variant in ('classic','auto_four'):
            nine=card_id(9);six=card_id(6)
            p=scenario([nine,card_id(4)],[])
            p.variant=variant;p.hands[1]=[six]
            p.play(dict(kind='play',cards=[nine]))
            self.assertEqual(p.turn,0)
            self.assertFalse(p.pile)
            self.assertEqual(set(p.hands[1]),{six,nine})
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
        p=scenario([card_id(9),card_id(4)],[])
        p.hands[1]=[];p.face_up[1]=[card_id(6),card_id(5)]
        p.play(dict(kind='play',cards=[card_id(9)]))
        self.assertEqual(p.turn,0)
        self.assertEqual(p.face_up[1],[card_id(6),card_id(5)])
        self.assertEqual(p.hands[1],[card_id(9)])

    def test_hidden_card_is_not_inspected_before_revealing(self):
        p=scenario([card_id(9),card_id(5)],[])
        p.hands[1]=[];p.face_down[1]=[card_id(4),None,None]
        p.play(dict(kind='play',cards=[card_id(9)]))
        self.assertEqual(p.turn,1)
        self.assertFalse(p.automatic_pickups)
        self.assertEqual(p.legal_actions(),[dict(kind='blind',index=0)])
        p.play(dict(kind='blind',index=0))
        self.assertFalse(p.pile)
        self.assertEqual(set(p.hands[1]),{card_id(4),card_id(9)})
        self.assertEqual(p.turn,0)

if __name__=='__main__':unittest.main()
