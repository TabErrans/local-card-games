"""Versioned reconstruction of saved games without loading a neural policy."""
from functools import partial
from .rules import Game, RULES
from .rules_v1 import Game as V1
from .rules_v2 import Game as V2
from .rules_v3 import Game as V3
from .rules_v4 import Game as V4
from .rules_v5 import Game as V5
from .rules_v6 import Game as V6
from .rules_v7 import Game as V7


def game_class(rules, variant='classic', three_mode='transparent'):
    versions = {
        'base-v1': V1, 'seven-eight-v2': V2, 'initial-swap-v3': V3,
        'transparent-start-v4': V4, 'four-in-hand-v5': partial(V5, variant=variant),
        'seven-inclusive-v6': partial(V6, variant=variant),
        'automatic-pickup-v7': partial(V7, variant=variant, three_mode=three_mode),
        RULES: partial(Game, variant=variant, three_mode=three_mode),
    }
    if rules not in versions:
        raise ValueError('Unsupported rules version')
    return versions[rules]
