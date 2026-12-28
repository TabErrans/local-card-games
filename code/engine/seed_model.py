"""Seed a new desktop installation, without changing an existing active model."""
from engine import serialization as json
from games.shithead.learning import ACTIVE, active, model_path


def initialize():
    if ACTIVE.exists():
        return False
    seed = active()
    if not model_path(seed['model']).is_file():
        return False
    ACTIVE.parent.mkdir(parents=True, exist_ok=True)
    try:
        with ACTIVE.open('x', encoding='utf-8') as stream:
            json.dump(seed, stream)
    except FileExistsError:
        return False
    return True


if __name__ == '__main__':
    initialize()
