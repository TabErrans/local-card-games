"""Build a portable desktop ZIP from an allowlist, without private data or keys."""
import argparse
import os
import platform
import shutil
import subprocess
import tempfile
import time
import zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
MODELS = {'experience_terminal_draw_01.npz', 'experience_inventory.npz',
          'experience_blocked_faceup.npz', 'estratega_v1.npz', 'maestro_v1.npz', 'model_ranking.json',
          'taberrans_v1.npz', 'taberrans_v1.json', 'initial_v6.npz',
          'modelo_inicial.npz', 'modelo_10000.npz', 'modelo_brisca.npz', 'modelo_mixto.npz'}


def paths():
    for folder in ('decks', 'engine', 'games', 'interface', 'installer', 'docs', 'tools'):
        for path in (ROOT / folder).rglob('*'):
            if not path.is_file(): continue
            parts = path.relative_to(ROOT).parts
            if any(part in parts for part in ('__pycache__', '.godot', '.runtime', 'previous-launchers')): continue
            if path.suffix in ('.pyc', '.import'): continue
            if parts[0] == 'games':
                if 'data' in parts or 'exports' in parts: continue
                if path.suffix in ('.npz', '.json') and 'fixtures' not in parts:
                    if path.name not in MODELS and not (path.name.startswith('initial_v') and path.suffix in ('.npz', '.json')): continue
            yield path
    for name in ('README.md', 'Install.sh', 'Install.cmd', 'Play.sh', 'Play.cmd', '.gitignore'):
        yield ROOT / name


def package(target_platform=None):
    target_platform = target_platform or ('windows' if platform.system() == 'Windows' else 'linux')
    if target_platform not in ('windows', 'linux'): raise ValueError('Unsupported desktop target')
    out = ROOT / 'dist'
    out.mkdir(exist_ok=True)
    target = out / ('TabErrans-Cards-' + target_platform + '-' + time.strftime('%Y%m%d-%H%M%S') + '.zip')
    with tempfile.TemporaryDirectory() as temporary:
        if target_platform == 'linux':
            compiler = os.environ.get('CC') or shutil.which('gcc') or shutil.which('cc')
            if not compiler: raise RuntimeError('A C compiler is required to build the Linux launcher')
            launcher = Path(temporary) / 'Play'
            subprocess.run([compiler, '-O2', str(ROOT / 'installer/launcher.c'), '-o', str(launcher)], check=True)
            launcher.chmod(0o755)
        with zipfile.ZipFile(target, 'x', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for path in paths():
                archive.write(path, Path('LocalCards/code') / path.relative_to(ROOT))
            if target_platform == 'linux':
                archive.write(launcher, 'LocalCards/Play')
            else:
                archive.writestr('LocalCards/Play.cmd', '@echo off\r\ncall "%~dp0code\\Play.cmd"\r\n')
            for name in ('README.md', 'README.es.md', 'LICENSE', 'NOTICE'):
                document = ROOT.parent / name
                if document.exists(): archive.write(document, 'LocalCards/' + name)
    return target


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=['linux', 'windows'])
    args = parser.parse_args()
    print(package(args.platform))
