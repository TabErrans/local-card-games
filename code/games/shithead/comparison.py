"""Local base-versus-learned evaluation; simulations never enter human history."""
import os, subprocess, sys, time, uuid
from engine import serialization as json
from pathlib import Path
import numpy as np
from engine.file_lock import exclusive
from .rules import Game,RULES
from .network import Network,BASE_MODEL,BASE,load_policy
from .learning import DATA,MATCHES,active,model_path,write_json,training_files
from .dataset import match_examples,COMPATIBLE_RULES
from .training import fit,save
DIRECTORY=DATA/'comparisons'
STATUS=DIRECTORY/'status.json'

def status():return json.loads(STATUS.read_text()) if STATUS.exists() else dict(state='idle')
def start():
    if os.environ.get('CARDS_ANDROID')=='1':
        from engine.mobile_tasks import submit
        if not training_files():return dict(state='error',error='Play and finish at least one game first.')
        if submit('comparison',run):
            return dict(state='queued',pid=os.getpid())
        return status()
    DIRECTORY.mkdir(parents=True,exist_ok=True)
    with exclusive(DIRECTORY/'launch.lock'):
        current=status()
        if current.get('state') in ('queued','running'):
            pid=current.get('pid')
            if pid:
                try:
                    if os.name=="nt":
                        import ctypes
                        handle=ctypes.windll.kernel32.OpenProcess(0x1000,False,pid)
                        if not handle:raise OSError("Process ended")
                        ctypes.windll.kernel32.CloseHandle(handle)
                    else:os.kill(pid,0)
                    return current
                except OSError:pass
        if not training_files():return dict(state='error',error='Play and finish at least one game first.')
        with (DIRECTORY/('run-'+uuid.uuid4().hex+'.log')).open('x') as log:
            env=os.environ.copy();env['OPENBLAS_NUM_THREADS']='1'
            p=subprocess.Popen([sys.executable,'-m','games.shithead.comparison'],cwd=BASE.parents[1],env=env,stdout=log,stderr=subprocess.STDOUT)
        value=dict(state='queued',pid=p.pid);write_json(STATUS,value);return value

def run(candidate_path=None,human_count=0,candidate_class=load_policy):
    DIRECTORY.mkdir(parents=True,exist_ok=True)
    with exclusive(DIRECTORY/'run.lock'):
        started=time.perf_counter();identifier=time.strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8]
        state=dict(state='running',pid=os.getpid(),played=0,total=1000)
        with exclusive(DIRECTORY/'launch.lock'):write_json(STATUS,state)
        try:
            base=Network();name=active()['model'];candidate=load_policy(model_path(name));experimental=False
            if candidate_path is None:
                metadata=model_path(name).with_suffix('.json')
                if metadata.exists():human_count=json.loads(metadata.read_text()).get('human_matches',0)
            if candidate_path is not None:
                candidate=candidate_class(candidate_path);name=str(candidate_path)
                experimental=Path(candidate_path).resolve()!=model_path(active()['model']).resolve()
            # If no learned weights were accepted, compare a real trained candidate,
            # selecting the best trained epoch (not epoch zero), without activating it.
            if all(np.array_equal(a,b) for a,b in zip(base.parameters,candidate.parameters)):
                xs=[];ys=[]
                for path in training_files():
                    record=json.loads(path.read_text())
                    if record.get('rules') not in COMPATIBLE_RULES:continue
                    x,y=match_examples(record['seed'],record['moves'],record.get('deck','french'),record.get('variant','classic'),record.get('three_mode','transparent'),rules=record['rules'])
                    xs.append(x);ys.append(y);human_count+=1
                if not xs:raise ValueError('No completed compatible human matches')
                xh=np.concatenate(xs);yh=np.concatenate(ys)
                with np.load(BASE_MODEL.with_name('experience_blocked_faceup.npz'),allow_pickle=False) as data:
                    rng=np.random.default_rng(42);idx=rng.choice(len(data['x']),6000,replace=False);ih=rng.choice(len(xh),2000)
                    x=np.concatenate([data['x'][idx],xh[ih]]);y=np.concatenate([data['y'][idx],yh[ih]])
                    ps,h=fit(base.parameters,x,y,data['xv'],data['yv'],epochs=12,rate=.0003,include_initial=False)
                path=DIRECTORY/('candidate-'+identifier+'.npz');save(path,ps);candidate=Network(path);name=path.name;experimental=True
            counts=dict(base_wins=0,learned_wins=0,truncated=0);rows=[]
            for i in range(1000):
                # Identical seeds for pairs; swap which model controls each seat.
                seed=900000+i//2;seat=i%2;deck=['french','spanish','spanish48'][(i//2)%3];variant=['classic','auto_four'][(i//6)%2]
                three_mode=['transparent','copy_effect'][(i//12)%2]
                game=Game(seed,deck,variant,three_mode=three_mode)
                for turn in range(1200):
                    model=candidate if game.turn==seat else base
                    game.play(model.choose(game.observe(game.turn)))
                    if game.finished:break
                outcome='truncated' if not game.finished else 'learned_wins' if game.winner==seat else 'base_wins'
                counts[outcome]+=1
                rows.append(dict(seed=seed,learned_seat=seat,deck=deck,variant=variant,three_mode=three_mode,turns=turn+1,result=outcome))
                if (i+1)%50==0:write_json(STATUS,dict(state,played=i+1,**counts,candidate=name,experimental=experimental))
            by_rules={}
            for row in rows:
                key=row['variant']+'/'+row['three_mode']
                group=by_rules.setdefault(key,dict(base_wins=0,learned_wins=0,truncated=0))
                group[row['result']]+=1
            result=dict(by_rules=by_rules,state='done' ,played=1000,total=1000,**counts,candidate=name,experimental=experimental,human_matches_for_candidate=human_count,
                        identical_weights=all(np.array_equal(a,b) for a,b in zip(base.parameters,candidate.parameters)),seconds=time.perf_counter()-started,
                        rules=RULES,max_turns=1200,paired_seeds=True,rows=rows)
            write_json(DIRECTORY/('result-'+identifier+'.json'),result)
            result.pop('rows');write_json(STATUS,result)
        except Exception as exc:
            write_json(STATUS,dict(state='error',error=str(exc)));raise
if __name__=='__main__':run()
