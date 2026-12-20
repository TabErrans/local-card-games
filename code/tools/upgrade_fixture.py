"""Synthetic saved state for update tests; never uses a player's real history."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import shlex
import subprocess
import sys
import zipfile

PACKAGE = 'org.localcards.play.ci'


def create(root, output):
    sys.path.insert(0, str(root.resolve()))
    import numpy as np
    from games.shithead.learning import activo, ruta_modelo
    from games.shithead.network import load_policy
    from games.shithead.rules import Partida, RULES
    original = activo()
    with np.load(ruta_modelo(original['modelo']), allow_pickle=False) as source:
        weights = {k: source[k].copy() for k in ('w1', 'b1', 'w2', 'b2')}
    weights['w1'][0, 0] += 0.0001
    buffer = io.BytesIO()
    np.savez(buffer, **weights)
    saved = {}

    def put(relative, value):
        data = value if isinstance(value, bytes) else json.dumps(value, sort_keys=True).encode()
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        saved[relative] = hashlib.sha256(data).hexdigest()

    name = 'aprendido-ci-upgrade.npz'
    model_path = f'games/shithead/models/blocked-faceup-v8/{name}'
    put(model_path, buffer.getvalue())
    put(model_path.replace('.npz', '.json'), {'modelo_anterior': original['modelo'], 'family': 'inventory'})
    policy = load_policy(root / model_path)
    game = Partida(123)
    moves = []
    for _ in range(1200):
        action = {'tipo': 'bloqueo'} if game.can_claim_block else policy.elegir(game.observar(game.turno))
        moves.append(action)
        game.jugar(action)
        if game.terminada:
            break
    if not game.terminada:
        raise RuntimeError('Synthetic match did not finish')
    match_path = 'games/shithead/data/blocked-faceup-v8/matches/partida-123.json'
    put(match_path, dict(juego='shithead', reglas=RULES, semilla=123, baraja='francesa',
                        variante='classic', three_mode='transparent', movimientos=moves,
                        modelo=name, ganador=game.ganador, bloqueada=getattr(game, 'bloqueada', False),
                        completed=True))
    put('games/shithead/data/blocked-faceup-v8/activo.json', dict(modelo=name,
        family='inventory', objective='terminal_draw_01', human_only=True,
        procesadas=[saved[match_path]], training_scope={'id': 'ci-upgrade', 'root_model': name}))
    put('games/shithead/data/history-settings.json', {'limit_mib': 100})
    put('games/shithead/exports/ci-history.json', {'format': 'ci-preservation-probe', 'seed': 123})
    user = output / 'userdata'
    user.mkdir(parents=True, exist_ok=True)
    (user / 'interface.cfg').write_text('[general]\n\nlanguage="en"\nmobile_view=true\n')
    session = dict(semilla=424242, baraja='espanola48', reglas=RULES,
                   variante='auto_four', three_mode='copy_effect', difficulty='adaptive', movimientos=[])
    (user / 'shithead_actual.json').write_text(json.dumps(session))
    manifest = dict(files=saved, session=session,
                    code_sha256=hashlib.sha256((root / 'decks/deck.py').read_bytes()).hexdigest())
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2))
    print('Synthetic update fixture:', len(saved), 'files, one finished match, custom weights and settings')


def verify(root, output):
    manifest = json.loads((output / 'manifest.json').read_text())
    for relative, expected in manifest['files'].items():
        assert hashlib.sha256((root / relative).read_bytes()).hexdigest() == expected, relative
    assert hashlib.sha256((root / 'decks/deck.py').read_bytes()).hexdigest() == manifest['code_sha256']
    print('PASS: history, active model, weights, storage setting, export and refreshed code')


def adb(command, data=None):
    return subprocess.run(['adb', 'shell', '-T', 'run-as ' + PACKAGE + ' sh -c ' + shlex.quote(command)],
                          input=data, capture_output=True, check=True).stdout


def android_seed(root, output):
    manifest = json.loads((output / 'manifest.json').read_text())
    for relative in manifest['files']:
        target = 'files/cards/' + relative
        adb('mkdir -p ' + shlex.quote(str(Path(target).parent)))
        adb('cat > ' + shlex.quote(target), (root / relative).read_bytes())
    paths = adb('find files -name interface.cfg').decode().splitlines()
    if len(paths) != 1:
        raise RuntimeError('Expected exactly one Godot user settings file: ' + repr(paths))
    directory = str(Path(paths[0]).parent)
    (output / 'android-user-dir.txt').write_text(directory)
    for name in ('interface.cfg', 'shithead_actual.json'):
        adb('cat > ' + shlex.quote(directory + '/' + name), (output / 'userdata' / name).read_bytes())
    # A new APK must refresh bundled source while retaining personal state.
    adb('cat > files/cards/decks/deck.py', b"raise RuntimeError('Stale bundled code was not updated')\n")
    print('Seeded previous CI app with synthetic user data and stale source')


def android_verify(output):
    manifest = json.loads((output / 'manifest.json').read_text())
    for relative, expected in manifest['files'].items():
        data = adb('cat ' + shlex.quote('files/cards/' + relative))
        assert hashlib.sha256(data).hexdigest() == expected, relative
    source = adb('cat files/cards/decks/deck.py')
    assert hashlib.sha256(source).hexdigest() == manifest['code_sha256'], 'Bundled code not refreshed'
    directory = (output / 'android-user-dir.txt').read_text()
    config = adb('cat ' + shlex.quote(directory + '/interface.cfg')).decode()
    assert 'language="en"' in config and 'mobile_view=true' in config, config
    session = json.loads(adb('cat ' + shlex.quote(directory + '/shithead_actual.json')))
    assert session == manifest['session'], 'Current game changed during update'
    print('PASS: Android update preserves history, trained model, settings, language and current game')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['create', 'verify', 'android-seed', 'android-verify'])
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--bundle', type=Path)
    args = parser.parse_args()
    if args.action == 'create' and args.root.resolve() == Path(__file__).resolve().parents[1]:
        raise SystemExit('Use an isolated test installation, never this working copy.')
    args.output.mkdir(parents=True, exist_ok=True)
    if args.bundle:
        args.root.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(args.bundle) as bundle:
            for name in bundle.namelist():
                if Path(name).is_absolute() or '..' in Path(name).parts:
                    raise ValueError('Unsafe bundle path')
            bundle.extractall(args.root)
    if args.action == 'android-verify':
        android_verify(args.output)
    else:
        {'create': create, 'verify': verify, 'android-seed': android_seed}[args.action](args.root, args.output)
