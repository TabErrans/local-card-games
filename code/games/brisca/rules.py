"""Two-player Brisca engine, independent of UI and strategies.

Variant: 40 cards, three per hand, without following-suit or overtaking obligations,
and without exchanging the trump card. The trick winner draws first and leads.
The final trick awards no extra points.
"""

from dataclasses import dataclass
from enum import Enum
from engine.shuffle import shuffled

from decks.deck import deck

class Suit(Enum):
    COINS = 'coins'
    CUPS = 'cups'
    SWORDS = 'swords'
    CLUBS = 'clubs'


class Rank(Enum):
    # Printed number, captured points, strength within the suit.
    TWO = (2, 0, 1)
    FOUR = (4, 0, 2)
    FIVE = (5, 0, 3)
    SIX = (6, 0, 4)
    SEVEN = (7, 0, 5)
    JACK = (10, 2, 6)
    KNIGHT = (11, 3, 7)
    KING = (12, 4, 8)
    THREE = (3, 10, 9)
    ACE = (1, 11, 10)

    def __init__(self, number: int, points: int, strength: int):
        self.number = number
        self.points = points
        self.strength = strength


@dataclass(frozen=True)
class Card:
    suit: Suit
    rank: Rank

    @property
    def points(self) -> int:
        return self.rank.points

    @property
    def strength(self) -> int:
        return self.rank.strength

    def __str__(self) -> str:
        return f"{self.rank.name.lower()} of {self.suit.value}"


@dataclass(frozen=True)
class Trick:
    lead: int
    first: Card
    second: Card
    winner: int

    @property
    def points(self) -> int:
        return self.first.points + self.second.points


def second_card_wins(first: Card, second: Card, trump: Suit) -> bool:
    """An off-suit card wins only when it is a trump."""
    if second.suit == first.suit:
        return second.strength > first.strength
    return second.suit == trump


@dataclass(frozen=True)
class Observation:
    """Information available to an agent, excluding stock and opponent hand."""
    player: int
    hand: tuple[Card, ...]
    trump: Suit
    trump_card: Card
    turn: int
    table: tuple[tuple[int, Card], ...]
    points: tuple[int, int]
    cards_to_draw: int
    history: tuple[Trick, ...]
    finished: bool


class Game:
    def __init__(self, seed: int | None = None):
        # An optional seed reproduces the deal for debugging.
        ranks_by_number = {rank.number: rank for rank in Rank}
        self._stock = [Card(Suit(c.suit), ranks_by_number[c.value])
                      for c in deck('spanish')]
        self._stock = shuffled(self._stock, seed)
        self._hands: list[list[Card]] = [[], []]
        for _ in range(3):
            for hand in self._hands:
                hand.append(self._stock.pop(0))
        self.trump_card = self._stock[-1]
        self.trump = self.trump_card.suit
        self.turn = 0
        self._table: list[tuple[int, Card]] = []
        self._points = [0, 0]
        self._history: list[Trick] = []

    @property
    def finished(self) -> bool:
        return not any(self._hands) and not self._table

    @property
    def points(self) -> tuple[int, int]:
        return tuple(self._points)

    @property
    def winner(self) -> int | None:
        """None for a tie or an unfinished match."""
        if not self.finished or self._points[0] == self._points[1]:
            return None
        return 0 if self._points[0] > self._points[1] else 1

    def observe(self, player: int) -> Observation:
        if player not in (0, 1):
            raise ValueError('Player must be 0 or 1')
        return Observation(
            player, tuple(self._hands[player]), self.trump,
            self.trump_card, self.turn, tuple(self._table),
            self.points, len(self._stock), tuple(self._history), self.finished,
        )

    def play(self, player: int, card: Card) -> Trick | None:
        """Validate a move. Return the completed trick, or None.

        The engine accepts the card chosen by a human or agent.
        Invalid moves are rejected before state changes.
        """
        if self.finished:
            raise ValueError('The match has finished')
        if player != self.turn:
            raise ValueError("It is not that player's turn")
        if card not in self._hands[player]:
            raise ValueError("The card is not in the player's hand")
        self._hands[player].remove(card)
        self._table.append((player, card))
        if len(self._table) == 1:
            self.turn = 1 - player
            return None

        lead, first = self._table[0]
        response, second = self._table[1]
        winner = response if second_card_wins(first, second, self.trump) else lead
        trick = Trick(lead, first, second, winner)
        self._points[winner] += trick.points
        self._history.append(trick)
        self._table.clear()
        for following in (winner, 1 - winner):
            if self._stock:
                self._hands[following].append(self._stock.pop(0))
        self.turn = winner
        return trick
