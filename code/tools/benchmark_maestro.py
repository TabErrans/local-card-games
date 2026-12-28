"""Reproduce the Maestro vs Estratega confirmation tournament."""
from collections import Counter
from multiprocessing import get_context
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from games.shithead.network import load_policy
from games.shithead.rules import Game

MODELS = Path(__file__).resolve().parents[1] / 'games/shithead/models'
POLICIES = [load_policy(MODELS / name) for name in ('maestro_v1.npz', 'estratega_v1.npz')]


def play(seed, seat):
    game = Game(seed, 'french', 'classic', three_mode='transparent')
    for _ in range(1200):
        if game.can_claim_block:
            game.play({'kind': 'blocked'})
            return 'draw'
        policy = POLICIES[game.turn ^ seat]
        game.play(policy.choose(game.observe(game.turn)))
        if game.finished:
            return 'win' if game.winner == seat else 'loss'
    return 'unfinished'


def paired(seed):
    return [play(seed, seat) for seat in (0, 1)]


if __name__ == '__main__':
    with get_context('spawn').Pool(8) as pool:
        pairs = pool.map(paired, range(81500000, 81501000))
    print(Counter(result for pair in pairs for result in pair))
    print(Counter(pair.count('win') - pair.count('loss') for pair in pairs))
