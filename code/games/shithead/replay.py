"""Versioned reconstruction of saved games without loading a neural policy."""
from functools import partial
from .rules import Partida, RULES
from .rules_v1 import Partida as V1
from .rules_v2 import Partida as V2
from .rules_v3 import Partida as V3
from .rules_v4 import Partida as V4
from .rules_v5 import Partida as V5
from .rules_v6 import Partida as V6
from .rules_v7 import Partida as V7


def game_class(rules, variant='classic', three_mode='transparent'):
    versions = {
        'base-v1': V1, 'seven-eight-v2': V2, 'initial-swap-v3': V3,
        'transparent-start-v4': V4, 'four-in-hand-v5': partial(V5, variante=variant),
        'seven-inclusive-v6': partial(V6, variante=variant),
        'automatic-pickup-v7': partial(V7, variante=variant, three_mode=three_mode),
        RULES: partial(Partida, variante=variant, three_mode=three_mode),
    }
    if rules not in versions:
        raise ValueError('Unsupported rules version')
    return versions[rules]
