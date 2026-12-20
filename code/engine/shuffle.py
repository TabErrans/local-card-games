"""Shared, deterministic shuffling for all local card games."""
import random


def shuffled(cards, seed=None):
    result=list(cards)
    random.Random(seed).shuffle(result)
    return result
