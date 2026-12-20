"""Read-only first-run checks. Never downloads dependencies or resets models."""
import importlib.util
import shutil
import os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def check():
    from games.shithead.rules import RULES
    model=ROOT/'games/shithead/models/initial_v6.npz'
    replay=model.with_name('experience_inventory.npz')
    numpy=importlib.util.find_spec('numpy') is not None
    ready=numpy and model.is_file() and replay.is_file() and model.with_name('estratega_v1.npz').is_file()
    error=''
    if ready:
        try:
            from games.shithead.network import Red
            from games.shithead.learning import activo,ruta_modelo
            Red(ruta_modelo(activo()['modelo']))
            from games.shithead.network_inventory import Red as InventoryNetwork
            InventoryNetwork(ruta_modelo('estratega_v1'))
        except Exception as exc:ready=False;error=str(exc)
    return dict(ready=ready,python=True,numpy=numpy,godot=bool(shutil.which('godot') or os.environ.get('CARD_GODOT')),model=model.is_file(),replay=replay.is_file(),rules=RULES,error=error)

def procesar(request):return check()
