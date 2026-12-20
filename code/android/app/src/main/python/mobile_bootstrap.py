"""Install bundled engine into app-private storage; retain matches and learned models."""
import json
import os
from pathlib import Path
import sys
import threading
import zipfile

os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
os.environ['CARDS_ANDROID'] = '1'
_ready = False
_lock = threading.RLock()


def initialize(files_dir):
    global _ready
    if _ready:
        return
    root = Path(files_dir) / 'cards'
    root.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(Path(__file__).with_name('engine.zip')) as bundle:
        for entry in bundle.infolist():
            relative = Path(entry.filename)
            if relative.is_absolute() or '..' in relative.parts:
                raise ValueError('Invalid bundled path')
            target = root / relative
            if entry.is_dir():
                continue
            # Only shipped code is refreshed. User data and weights are immutable here.
            if target.exists() and target.suffix != '.py':
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            temporary = target.with_name(target.name + '.installing')
            temporary.write_bytes(bundle.read(entry))
            temporary.replace(target)
    sys.path.insert(0, str(root))
    # Resume pending local learning after Android has reclaimed the app process.
    from games.shithead.learning import learn
    from engine.mobile_tasks import submit
    submit('learning', learn)
    _ready = True


def request(files_dir, game, payload):
    with _lock:
        try:
            initialize(files_dir)
            from engine import serialization as game_json
            if game == 'setup':
                import numpy
                return json.dumps({'ready': True, 'runtime': 'embedded', 'numpy': numpy.__version__})
            if game == 'shithead':
                from games.shithead.bridge import process
            elif game == 'brisca':
                from games.brisca.bridge import process
            else:
                raise ValueError('Unknown game')
            return game_json.dumps(process(game_json.loads(payload)), ensure_ascii=False)
        except Exception as error:
            return json.dumps({'error': str(error)}, ensure_ascii=False)
