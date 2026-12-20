"""One entry point: always open the game's own welcome/setup screen."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def interface_fingerprint():
    digest=hashlib.sha256()
    for path in sorted((ROOT/'interface').rglob('*')):
        relative=path.relative_to(ROOT/'interface')
        if not path.is_file() or any(part in ('.godot','__pycache__') for part in relative.parts):continue
        digest.update(relative.as_posix().encode());digest.update(b'\0')
        with path.open('rb') as stream:
            for block in iter(lambda:stream.read(1024*1024),b''):digest.update(block)
    return digest.hexdigest()

def launch():
    runtime=ROOT/'.runtime';runtime.mkdir(exist_ok=True)
    config=runtime/'installed.json'
    data=json.loads(config.read_text()) if config.exists() else {}
    executable=data.get('godot')
    if not executable or not Path(executable).exists():
        executable=shutil.which('godot') or shutil.which('godot4')
    if not executable:
        from install import godot
        executable=godot(runtime)
    python=data.get('python',sys.executable)
    if not Path(python).exists():python=sys.executable
    env=os.environ.copy();env['CARD_PYTHON']=python;env['CARD_GODOT']=executable;env['OPENBLAS_NUM_THREADS']='1';env['PYTHONUTF8']='1';env['PYTHONIOENCODING']='utf-8'
    # Refresh imports on first launch AND after replacing source/assets in an update.
    fingerprint=interface_fingerprint()
    stamp=runtime/'interface-import.sha256'
    previous=stamp.read_text().strip() if stamp.exists() else ''
    if previous!=fingerprint or not (ROOT/'interface/.godot/global_script_class_cache.cfg').exists():
        log=runtime/'first-import.log'
        with log.open('w') as stream:
            subprocess.run([executable,'--headless','--editor','--path',str(ROOT/'interface'),'--import','--quit'],cwd=ROOT,env=env,stdout=stream,stderr=subprocess.STDOUT,check=True)
        temporary=stamp.with_suffix('.tmp');temporary.write_text(interface_fingerprint());temporary.replace(stamp)
    if os.environ.get('CARDS_HEADLESS_TEST')=='1':
        subprocess.run([executable,'--headless','--path',str(ROOT/'interface'),'--quit-after','30'],cwd=ROOT,env=env,check=True)
    else:
        subprocess.Popen([executable,'--path',str(ROOT/'interface')],cwd=ROOT,env=env)
if __name__=='__main__':launch()
