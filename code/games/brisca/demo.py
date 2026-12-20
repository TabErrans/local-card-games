"""Command-line example. Both example agents choose randomly."""
import random
from games.brisca.rules import Game


def main():
    game = Game()
    agent = random.Random()
    print(f"Triunfo: {game.trump_card}")
    while not game.finished:
        player = game.turn
        observation = game.observe(player)
        card = agent.choice(observation.hand)
        print(f"Jugador {player + 1}: {card}")
        trick = game.play(player, card)
        if trick is not None:
            print(f"  Gana {trick.winner + 1}: +{trick.points} points")
    print(f"Final score: {game.points}")
    print("Empate" if game.winner is None else f"Gana {game.winner + 1}")


if __name__ == "__main__":
    main()
