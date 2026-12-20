"""Seed a new desktop installation, without changing an existing active model."""
from engine import serialization as json
from games.shithead.learning import ACTIVE, model_path


def initialize():
    if ACTIVE.exists():
        return False
    model = 'taberrans_v1'
    if not model_path(model).is_file():
        return False
    ACTIVE.parent.mkdir(parents=True, exist_ok=True)
    try:
        with ACTIVE.open('x', encoding='utf-8') as stream:
            json.dump(dict(model=model, family='inventory', objective='terminal_draw_01',
                           human_only=True, processed=[],
                           training_scope=dict(id='taberrans-v1', root_model=model)), stream)
    except FileExistsError:
        return False
    return True


if __name__ == '__main__':
    initialize()
