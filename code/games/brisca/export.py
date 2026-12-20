"""Export decks and an engine match as local Godot data."""
from dataclasses import asdict
from engine import serialization as json
from pathlib import Path
import random
from decks.deck import deck
from games.brisca.rules import Game

ROOT = Path(__file__).resolve().parents[2]
SUITS = {'coins': 'coins', 'cups': 'cups', 'swords': 'swords', 'clubs': 'clubs'}


def image(kind, suit, value):
    name = f'card_{SUITS[suit]}_{value:02}.svg' if kind == 'spanish' else f'{suit}_{value:02}.png'
    return f"res://assets/{'spanish' if kind=='spanish' else 'french'}/{name}"


def engine_card(c):
    return dict(name=c.rank.name.title(), suit=c.suit.value, value=c.rank.number,
                points=c.points, image=image('spanish', c.suit.value, c.rank.number))


def data():
    decks = {}
    for name, kind, full in [('spanish','spanish',False), ('spanish48','spanish',True), ('french','french',False)]:
        decks[name] = [dict(asdict(c), image=image(c.kind,c.suit,c.value))
                           for c in deck(kind, include_eights_and_nines=full)]
    p = Game()
    rng = random.Random()
    states = []
    table = []
    message = 'Cards dealt. Agent A leads.'
    while True:
        view = p.observe(0)
        states.append(dict(hands=[[engine_card(c) for c in p.observe(j).hand] for j in (0,1)],
                            points=p.points, table=list(table), message=message,
                            stock=view.cards_to_draw, tricks=len(view.history)))
        if p.finished:
            break
        player = p.turn
        view = p.observe(player)
        c = rng.choice(view.hand)
        table = [dict(player=j, card=engine_card(card)) for j,card in view.table]
        table.append(dict(player=player,card=engine_card(c)))
        trick = p.play(player,c)
        message = f"Agent {'AB'[player]} plays {c}."
        if trick:
            message += f" Gana {'AB'[trick.winner]}: +{trick.points} points."
        if p.finished:
            message += ' Tie.' if p.winner is None else f" Match winner: {'AB'[p.winner]}."
    return dict(decks=decks, states=states, trump=str(p.trump_card))


if __name__ == '__main__':
    destination = ROOT / 'interface' / 'data' / 'brisca_replay.json'
    if destination.exists():
        # Keep the previous match when regenerating.
        number=1
        while (destination.parent/f'datos-anteriores-{number}.json').exists(): number+=1
        destination.rename(destination.parent/f'datos-anteriores-{number}.json')
    destination.write_text(json.dumps(data(), ensure_ascii=False))
    print(destination)
