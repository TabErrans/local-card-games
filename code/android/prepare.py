"""Stage a mobile release without copying desktop history or personal paths."""

from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from engine import serialization as json


def stage_engine():
    destination = HERE / 'app/src/main/python/engine.zip'
    with zipfile.ZipFile(destination, 'w', zipfile.ZIP_DEFLATED) as out:
        for folder in ('decks', 'engine', 'games'):
            for path in (ROOT / folder).rglob('*.py'):
                if path.name.startswith('test_') or 'tests' in path.parts:
                    continue
                out.write(path, path.relative_to(ROOT))
        models = ROOT / 'games/shithead/models'
        for name in ('initial_v6.npz', 'estratega_v1.npz', 'model_ranking.json',
                     'experience_terminal_draw_01.npz', 'experience_inventory.npz',
                     'experience_blocked_faceup.npz'):
            out.write(models / name, (models / name).relative_to(ROOT))
        for path in (ROOT / 'games/brisca').glob('*.npz'):
            out.write(path, path.relative_to(ROOT))
        active_path = ROOT / 'games/shithead/data/blocked-faceup-v8/activo.json'
        active = json.loads(active_path.read_text()) if active_path.exists() else dict(model='taberrans_v1', family='inventory', objective='terminal_draw_01')
        name = active['model']
        model = models / 'taberrans_v1.npz' if name == 'taberrans_v1' else models / 'blocked-faceup-v8' / name
        out.write(model, model.relative_to(ROOT))
        # Mobile starts a new lineage from these exact weights. No private histories.
        out.writestr(str(model.with_suffix('.json').relative_to(ROOT)), json.dumps({
            'model': name, 'family': 'inventory', 'mobile_seed': True,
            'objective': active.get('objective', 'terminal_draw_01')}))
        active.update(processed=[], human_only=True,
                      training_scope={'id': 'android-v1', 'root_model': name})
        out.writestr('games/shithead/data/blocked-faceup-v8/activo.json', json.dumps(active))
        out.writestr('games/shithead/data/history-settings.json', '{"limit_mib":10}')
    return name


def stage_godot(binary):
    project = HERE / 'generated/godot'
    shutil.copytree(ROOT / 'interface', project, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns('.godot', 'tests', '__pycache__', 'export_presets.cfg'))
    config = project / 'project.godot'
    text = config.read_text().replace('window/stretch/mode="canvas_items"',
        'window/stretch/mode="canvas_items"\nwindow/stretch/aspect="keep"\nwindow/handheld/orientation=0')
    text += '\n[input_devices]\npointing/emulate_mouse_from_touch=true\n'
    config.write_text(text)
    (project / 'export_presets.cfg').write_text('''[preset.0]
name="Android assets"
platform="Android"
runnable=true
export_filter="all_resources"
include_filter="*.json"
exclude_filter="run_bridge.py"
script_export_mode=1
[preset.0.options]
architectures/arm64-v8a=true
architectures/x86_64=true
''')
    subprocess.run([binary, '--headless', '--path', str(project), '--editor', '--import'], check=True)
    packed = HERE / 'generated/godot.zip'
    subprocess.run([binary, '--headless', '--path', str(project), '--export-pack',
                    'Android assets', str(packed)], check=True)
    assets = HERE / 'app/src/main/assets'
    assets.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(packed) as archive:
        archive.extractall(assets)
    shutil.copyfile(ROOT / 'interface/CREDITS.md', assets / 'CREDITS.md')
    shutil.copyfile(ROOT / 'interface/addons/card-framework/LICENSE', assets / 'CARD_FRAMEWORK_LICENSE.txt')
    for name in ('LICENSE', 'NOTICE'):
        source = ROOT.parent / name
        if source.exists():
            shutil.copyfile(source, assets / (name + '.txt'))
    icons = HERE / 'app/src/main/res/drawable'
    icons.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / 'interface/assets/play-icon.png', icons / 'play_icon.png')


if __name__ == '__main__':
    print('Bundled model:', stage_engine(), flush=True)
    stage_godot(sys.argv[1])
