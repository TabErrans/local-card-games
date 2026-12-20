"""Reject blank or obscured CI screenshots. Pillow is a CI-only dependency."""
import sys
import numpy as np
from PIL import Image


def check(path):
    with Image.open(path) as image:
        pixels = np.asarray(image.convert('RGB'), dtype=np.int16)
    red, green, blue = pixels[..., 0], pixels[..., 1], pixels[..., 2]
    felt = (green > red + 4) & (green > blue + 2) & (green < 100)
    cards = (red > 180) & (green > 175) & (blue > 150)
    felt_fraction, card_fraction = float(felt.mean()), float(cards.mean())
    print(f'{path}: felt={felt_fraction:.1%}, cards={card_fraction:.1%}')
    if felt_fraction < 0.4 or card_fraction < 0.03:
        raise SystemExit('Expected the card table and visible cards; screenshot is blank or obscured.')


if __name__ == '__main__':
    check(sys.argv[1])
