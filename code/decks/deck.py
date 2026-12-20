"""Reusable cards. Points and strength are defined by each game."""
from dataclasses import dataclass
import random
from engine.legacy_schema import normalize


@dataclass(frozen=True)
class Card:
    kind: str
    suit: str
    value: int
    name: str


def deck(kind: str = 'spanish', *, include_eights_and_nines: bool = False,
           shuffle: bool = False, seed: int | None = None) -> list[Card]:
    """Return a NEW deck, ordered by default, without jokers.

    Spanish: 40 cards, or 48 with include_eights_and_nines=True.
    French: 52 cards. The seed is used only when shuffle=True.
    """
    kind = normalize(kind.strip().lower())
    if kind == 'spanish':
        suits = ('coins', 'cups', 'swords', 'clubs')
        values = range(1, 13) if include_eights_and_nines else (1, 2, 3, 4, 5, 6, 7, 10, 11, 12)
        names = {1: 'Ace', 10: 'Jack', 11: 'Knight', 12: 'King'}
    elif kind == 'french':
        if include_eights_and_nines:
            raise ValueError('The 48-card option applies only to Spanish decks')
        suits = ('hearts', 'diamonds', 'clubs', 'spades')
        values = range(1, 14)
        names = {1: 'Ace', 11: "J", 12: "Q", 13: "K"}
    else:
        raise ValueError('Unknown deck kind: use spanish or french')
    cards = [Card(kind, suit, value, names.get(value, str(value)))
              for suit in suits for value in values]
    if shuffle:
        random.Random(seed).shuffle(cards)
    return cards
