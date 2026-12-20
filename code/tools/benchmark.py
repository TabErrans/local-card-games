"""Reproducible local measurements, isolated from real matches and checkpoints."""
import argparse, contextlib, io, json, os, platform, resource, subprocess, sys, tempfile, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

def size(path):return sum(p.stat().st_size for p in path.rglob('*') if p.is_file())
def worker(kind):
    import numpy as np
    from games.shithead.rules import Partida,RULES
    from games.shithead.network import Red,basico,MODELO_BASE,FEATURE_COUNT
    from games.shithead.training import generar,ajustar,guardar
    start=time.perf_counter();cpu=time.process_time();result={}
    with tempfile.TemporaryDirectory(prefix='cards-benchmark-') as tmp:
        out=Path(tmp)
        if kind in ('games','incremental'):
            red=Red();records=[];durations=[];truncated=0
            for seed in range(300000,300100):
                t=time.perf_counter();p=Partida(seed,variante=('classic' if seed%2 else 'auto_four'));moves=[]
                for _ in range(1200):
                    v=p.observar(p.turno);a=red.elegir(v) if p.turno==0 else basico(v)
                    moves.append(a);p.jugar(a)
                    if p.terminada:break
                durations.append(time.perf_counter()-t)
                if not p.terminada:truncated+=1;continue
                from functools import partial
                from games.shithead.history import enrich
                records.append(enrich(dict(juego='shithead',reglas=RULES,semilla=seed,baraja='francesa',variante=p.variante,movimientos=moves,ganador=p.ganador,modelo='inicial'),partial(Partida,variante=p.variante)))
            lengths=[len(json.dumps(r).encode()) for r in records]
            result.update(completed=len(records),truncated=truncated,match_json_bytes_mean=float(np.mean(lengths)),match_json_bytes_max=max(lengths),engine_match_seconds_mean=float(np.mean(durations)))
            if kind=='incremental':
                from unittest.mock import patch
                from games.shithead import learning as l
                data=out/'data';matches=data/'matches';models=out/'models';matches.mkdir(parents=True)
                (matches/'match.json').write_text(json.dumps(records[0]))
                baseline=time.perf_counter()
                with patch.multiple(l,DATOS=data,PARTIDAS=matches,MODELOS=models,ACTIVO=data/'active.json',ESTADO=data/'status.json'):
                    with contextlib.redirect_stdout(io.StringIO()):l.aprender()
                result['incremental_seconds']=time.perf_counter()-baseline
                result['incremental_disk_bytes']=size(out)
                result['incremental_report']=json.loads((data/'status.json').read_text())
        elif kind=='base':
            with contextlib.redirect_stdout(io.StringIO()):
                x,y,counts=generar(1000,10000);xv,yv,valid=generar(100000,500,20000)
                rng=np.random.default_rng(42)
                ps=[rng.normal(0,.2,(FEATURE_COUNT,32)).astype(np.float32),np.zeros(32,dtype=np.float32),rng.normal(0,.15,(32,1)).astype(np.float32),np.zeros(1,dtype=np.float32)]
                ps,h=ajustar(ps,x,y,xv,yv,epocas=40)
                guardar(out/'model.npz',ps)
                np.savez_compressed(out/'experience.npz',x=x,y=y,xv=xv,yv=yv)
            result.update(matches=counts,validation=valid,epochs=40,samples=len(x),checkpoint_bytes=(out/'model.npz').stat().st_size,replay_bytes=(out/'experience.npz').stat().st_size)
        result.update(wall_seconds=time.perf_counter()-start,cpu_seconds=time.process_time()-cpu,peak_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
    return result

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--worker',choices=['base','games','incremental']);args=parser.parse_args()
    if args.worker:print(json.dumps(worker(args.worker)));return
    env=os.environ.copy();env['OPENBLAS_NUM_THREADS']='1'
    result={'platform':platform.platform(),'python':sys.version,'cpu':platform.processor(),'logical_cpus':os.cpu_count(),'blas_threads':1,'units':'RSS MiB, disk bytes; desktop Linux, not Android','scenarios':{}}
    result['cpu_model']=next((l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),'unknown')
    for kind in ['games','incremental','base']:
        print('Measuring '+kind,flush=True)
        r=subprocess.run([sys.executable,__file__,'--worker',kind],env=env,text=True,capture_output=True,check=True)
        result['scenarios'][kind]=json.loads(r.stdout)
    result['project_bytes']=size(ROOT)
    result['assets_bytes']=size(ROOT/'interface/assets')
    target=ROOT/'reports'/('benchmark-'+time.strftime('%Y%m%d-%H%M%S')+'.json')
    target.write_text(json.dumps(result,indent=2));print(target)
if __name__=='__main__':main()
