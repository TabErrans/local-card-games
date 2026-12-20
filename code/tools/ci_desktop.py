"""Install a freshly extracted desktop ZIP and exercise the real launcher headlessly."""
import argparse
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def run(command, cwd, env, log):
    result = subprocess.run(command, cwd=cwd, env=env, capture_output=True,
                            text=True, encoding='utf-8', errors='replace', timeout=600)
    output = result.stdout + result.stderr
    log.write_text(output, encoding='utf-8')
    if result.returncode or 'SCRIPT ERROR:' in output or '\nERROR:' in output:
        print(output[-12000:])
        raise RuntimeError(f'Check failed: {log.name} (exit {result.returncode})')


def verify(archive, output):
    output.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
    with tempfile.TemporaryDirectory(prefix='cards clean install ') as temporary:
        directory = Path(temporary)
        with zipfile.ZipFile(archive) as package:
            names = package.namelist()
            for name in names:
                parts = Path(name).parts
                if Path(name).is_absolute() or '..' in parts: raise ValueError('Unsafe ZIP path')
                if any(part in parts for part in ('.runtime', '.signing', 'matches', 'sessions', 'exports')):
                    raise ValueError('Private/runtime data in package: ' + name)
            package.extractall(directory)
        app = directory / 'LocalCards'
        code = app / 'code'
        def isolate_user_data():
            project=code/'interface/project.godot'
            text=project.read_text(encoding='utf-8')
            text,count=re.subn(r'^config/name=.*$', 'config/name="LocalCards-CI-'+directory.name+'"',text,flags=re.M)
            assert count==1
            project.write_text(text,encoding='utf-8')
        isolate_user_data()
        assert not (code / '.runtime').exists()
        run([sys.executable, 'installer/install.py', '--no-launch'], code, env, output / 'installation.log')
        settings = json.loads((code / '.runtime/installed.json').read_text(encoding='utf-8'))
        python, godot = settings['python'], settings['godot']
        env.update(CARD_PYTHON=python, CARD_GODOT=godot)
        run([python, '-m', 'unittest', 'discover', '-s', 'games/shithead', '-t', '.'], code, env, output / 'engine.log')
        for test in ('test_shithead', 'test_mobile_layout', 'test_batch_features', 'test_hand_layout', 'test_brisca', 'test_startup'):
            run([godot, '--headless', '--path', 'interface', '--script', f'tests/{test}.gd', '--quit-after', '600'],
                code, env, output / (test + '.log'))
        # The same entry point as double click, with rendering disabled for CI GPUs.
        env['CARDS_HEADLESS_TEST'] = '1'
        if os.name == 'nt':
            command = [os.environ.get('COMSPEC', 'cmd.exe'), '/d', '/c', 'Play.cmd']
        else:
            launcher = app / 'Play'
            launcher.chmod(0o755)
            command = [str(launcher)]
        run(command, app, env, output / 'double-click-entry.log')
        # Update the same folder, retaining a genuine synthetic match and custom weights.
        fixture=output/'upgrade'
        run([python,str(ROOT/'tools/upgrade_fixture.py'),'create',str(code),str(fixture)],
            code,env,output/'upgrade-fixture.log')
        state_command=[godot,'--headless','--path','interface','--script','tests/test_update_state.gd','--']
        run(state_command+['write',str(fixture/'userdata')],code,env,output/'user-state-before.log')
        (code/'decks/deck.py').write_text("raise RuntimeError('Stale source')\n")
        (code/'.runtime/interface-import.sha256').write_text('previous-build')
        with zipfile.ZipFile(archive) as package:
            package.extractall(directory)
        isolate_user_data()
        if os.name!='nt':(app/'Play').chmod(0o755)
        run(command,app,env,output/'update-launcher.log')
        assert (code/'.runtime/interface-import.sha256').read_text()!='previous-build'
        run([python,str(ROOT/'tools/upgrade_fixture.py'),'verify',str(code),str(fixture)],
            code,env,output/'update-preservation.log')
        run([python,'installer/install.py','--no-launch'],code,env,output/'reinstall.log')
        run([python,str(ROOT/'tools/upgrade_fixture.py'),'verify',str(code),str(fixture)],
            code,env,output/'reinstall-preservation.log')
        run(state_command+['verify',str(fixture/'userdata')],code,env,output/'user-state-after.log')
        (output / 'result.json').write_text(json.dumps(dict(platform=sys.platform, install='passed',
            launcher='passed-headless', game_tests='passed', fresh_directory=True,
            update='preserved-synthetic-history-model-settings', reinstall='preserved',
            import_cache='refreshed'), indent=2))
    print('Clean install, packaged tests and launcher passed:', sys.platform)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--output', type=Path, default=ROOT / 'reports/ci-desktop')
    args = parser.parse_args()
    verify(args.archive.resolve(), args.output.resolve())
