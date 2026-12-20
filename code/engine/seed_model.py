"""Seed a new desktop installation, without changing an existing active model."""
import json
from games.shithead.learning import ACTIVO, ruta_modelo


def initialize():
    if ACTIVO.exists():
        return False
    model = 'taberrans_v1'
    if not ruta_modelo(model).is_file():
        return False
    ACTIVO.parent.mkdir(parents=True, exist_ok=True)
    try:
        with ACTIVO.open('x', encoding='utf-8') as stream:
            json.dump(dict(modelo=model, family='inventory', objective='terminal_draw_01',
                           human_only=True, procesadas=[],
                           training_scope=dict(id='taberrans-v1', root_model=model)), stream)
    except FileExistsError:
        return False
    return True


if __name__ == '__main__':
    initialize()
