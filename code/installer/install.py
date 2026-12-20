"""Shared Windows/Linux bootstrap. Network is used only during installation.
Run from an extracted package in a writable folder; game data stays in that folder.
"""
import argparse,hashlib,json,os,platform,shutil,subprocess,sys,urllib.request,venv,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
VERSION='4.5.1'
RELEASE=f'https://github.com/godotengine/godot-builds/releases/download/{VERSION}-stable/'

def target(system=None,machine=None):
    system=system or platform.system();machine=(machine or platform.machine()).lower()
    if system not in ('Windows','Linux'):raise RuntimeError('This installer supports Windows and Linux; macOS/iOS require separate packages.')
    if machine not in ('amd64','x86_64'):raise RuntimeError('This installer currently supports x86-64 desktops only.')
    return 'win64.exe' if system=='Windows' else 'linux.x86_64'

def download(url,path):
    print('Download:',url,flush=True)
    with urllib.request.urlopen(url,timeout=120) as source,path.open('wb') as out:shutil.copyfileobj(source,out)

def godot(runtime):
    for name in ('godot','godot4'):
        found=shutil.which(name)
        if found:
            version=subprocess.check_output([found,'--version'],text=True).strip()
            major,minor=map(int,version.split('.')[:2])
            if (major,minor)>=(4,5):return found
    suffix=target();basename=f'Godot_v{VERSION}-stable_{suffix}'
    folder=runtime/'godot';folder.mkdir(parents=True,exist_ok=True)
    executable=folder/basename
    if executable.exists():return str(executable)
    archive=folder/(basename+'.zip');manifest=folder/'SHA512-SUMS.txt'
    download(RELEASE+'SHA512-SUMS.txt',manifest)
    expected=None
    for line in manifest.read_text().splitlines():
        parts=line.split()
        if len(parts)==2 and parts[1].lstrip('*')==archive.name:expected=parts[0]
    if expected is None:raise RuntimeError('Official checksum not found for '+archive.name)
    download(RELEASE+archive.name,archive)
    if hashlib.sha512(archive.read_bytes()).hexdigest()!=expected:raise RuntimeError('Godot checksum mismatch; refusing to execute.')
    with zipfile.ZipFile(archive) as z:
        for entry in z.infolist():
            destination=(folder/entry.filename).resolve()
            if not destination.is_relative_to(folder.resolve()):raise RuntimeError('Unsafe archive path')
        z.extractall(folder)
    executable.chmod(0o755)
    return str(executable)

def install(launch=True):
    target()
    if sys.version_info<(3,11):raise RuntimeError('Python 3.11 or newer is required.')
    runtime=ROOT/'.runtime';runtime.mkdir(exist_ok=True)
    envpath=runtime/'python'
    python=envpath/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    if not python.exists():
        # Reuse an already available NumPy without downloading another copy.
        existing=subprocess.run([sys.executable,'-c','import numpy'],capture_output=True).returncode==0
        venv.EnvBuilder(with_pip=not existing,system_site_packages=existing).create(envpath)
    try:subprocess.run([str(python),'-c','import numpy'],check=True,capture_output=True)
    except subprocess.CalledProcessError:
        subprocess.run([str(python),'-m','pip','install','--only-binary=:all:','numpy>=2.3.5,<3'],check=True)
    subprocess.run([str(python),'-m','engine.seed_model'],cwd=ROOT,check=True)
    executable=godot(runtime)
    config=dict(python=str(python),godot=executable,platform=platform.system(),machine=platform.machine())
    (runtime/'installed.json').write_text(json.dumps(config,indent=2))
    env=os.environ.copy();env['CARD_PYTHON']=str(python);env['CARD_GODOT']=executable;env['OPENBLAS_NUM_THREADS']='1';env['PYTHONUTF8']='1';env['PYTHONIOENCODING']='utf-8'
    subprocess.run([executable,'--headless','--editor','--path',str(ROOT/'interface'),'--import','--quit'],env=env,check=True)
    subprocess.run([str(python),'-c','from engine.setup import check; import json; r=check(); print(json.dumps(r)); assert r["ready"]'],cwd=ROOT,env=env,check=True)
    print('Instalación terminada. Pulsa Abrir juego.',flush=True)
    if launch:subprocess.Popen([executable,'--path',str(ROOT/'interface')],env=env,cwd=ROOT)

if __name__=='__main__':
    import contextlib
    p=argparse.ArgumentParser();p.add_argument('--no-launch',action='store_true');p.add_argument('--in-game',action='store_true');args=p.parse_args()
    runtime=ROOT/'.runtime';runtime.mkdir(exist_ok=True)
    status=runtime/'install-status.json'
    def report(state,error=''):
        temporary=status.with_suffix('.tmp')
        temporary.write_text(json.dumps(dict(state=state,error=error)))
        temporary.replace(status)
    if args.in_game:
        report('running')
        with (runtime/'install.log').open('a') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
            try:
                install(False);report('done')
            except Exception as exc:
                report('error',str(exc));sys.exit(1)
    else:
        try:install(not args.no_launch)
        except Exception as exc:print('INSTALLATION FAILED:',exc,file=sys.stderr);sys.exit(1)
