"""Local incremental learning: new weight versions preserve earlier checkpoints."""
import contextlib
from engine.file_lock import exclusive
import hashlib
from engine import serialization as json
from pathlib import Path
import time
import uuid
import numpy as np
from .dataset import match_examples,COMPATIBLE_RULES
from .network import BASE,BASE_MODEL
from .network_inventory import Network,inputs
from .training import fit,save

DATA=BASE/'data'/'blocked-faceup-v8'
MATCHES=DATA/'matches'
MODEL_FILES=BASE/'models'/'blocked-faceup-v8'
ACTIVE=DATA/'activo-maestro.json'
STATE=DATA/'aprendizaje-maestro.json'


def write_json(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_name(path.name+'.'+uuid.uuid4().hex+'.tmp')
    temporary.write_text(json.dumps(value,ensure_ascii=False,indent=2))
    temporary.replace(path)


def active():
    previous=json.loads(ACTIVE.read_text()) if ACTIVE.exists() else None
    if previous and previous.get('family')=='inventory':return previous
    return dict(model='maestro_v1',processed=[],family='inventory',legacy_active=previous,
                objective='terminal_draw_01',human_only=True,
                training_scope=dict(id='maestro-v1',root_model='maestro_v1'))


def model_path(name):
    if name=='taberrans_v1':return BASE/'models'/'taberrans_v1.npz'
    if name=='initial':return BASE_MODEL
    if name in ('estratega_v1','maestro_v1'):return BASE/'models'/(name+'.npz')
    if not name.startswith('aprendido-') or Path(name).name!=name or not name.endswith('.npz'):
        raise ValueError('Invalid model name')
    return MODEL_FILES/name


def state():
    if STATE.exists():return json.loads(STATE.read_text())
    return dict(state='ready',message='Learning starts after your first completed match.')


def fingerprint(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def all_training_files():
    files=list(MATCHES.glob('*.json'))
    for rules in COMPATIBLE_RULES:
        if rules!=DATA.name:
            files.extend((DATA.parent/rules/'matches').glob('*.json'))
    return sorted(set(files))


def model_in_scope(name,root):
    seen=set()
    while name and name not in seen:
        if name==root:return True
        seen.add(name)
        try:
            metadata=json.loads(model_path(name).with_suffix('.json').read_text())
        except (ValueError,OSError):return False
        name=metadata.get('previous_model')
    return False


def training_files():
    files=all_training_files()
    root=active().get('training_scope',{}).get('root_model')
    if not root:return files
    eligible=[];models={}
    for path in files:
        try:record=json.loads(path.read_text())
        except (OSError,ValueError):continue
        if root=='maestro_v1' and record.get('difficulty')!='adaptive':continue
        name=record.get('model')
        if name not in models:models[name]=model_in_scope(name,root)
        if record.get('game_name')=='shithead' and models[name]:eligible.append(path)
    return eligible


def learn():
    DATA.mkdir(parents=True,exist_ok=True);MATCHES.mkdir(exist_ok=True);MODEL_FILES.mkdir(parents=True,exist_ok=True)
    # Each completed match queues a job; only one trains at a time.
    with exclusive(DATA/'aprendizaje.lock'):
        current=active();files=training_files()
        objective=current.get('objective','progress')
        human_only=current.get('human_only',False)
        if current.get('legacy_active'):
            archive=DATA/'archive'/('active-before-inventory-'+uuid.uuid4().hex+'.json')
            write_json(archive,current['legacy_active'])
        pending=[p for p in files if fingerprint(p) not in current.get('processed',[])]
        if not pending:return
        write_json(STATE,dict(state='training',message='Learning from your matches on this device…'))
        try:
            xs=[];ys=[];included=[];rejected=[]
            for file in files:
                try:
                    game=json.loads(file.read_text())
                    if game.get('game_name')!='shithead' or game.get('rules') not in COMPATIBLE_RULES:
                        raise ValueError('Mismatched rules')
                    x,y=match_examples(game['seed'],game['moves'],game.get('deck','french'),game.get('variant','classic'),game.get('three_mode','transparent'),rules=game['rules'],encoder=inputs,objective=objective)
                    xs.append(x);ys.append(y);included.append(fingerprint(file))
                except (ValueError,KeyError,TypeError) as exc:
                    rejected.append(dict(file=file.name,error=str(exc)))
            if not xs:raise ValueError('No valid completed matches to learn from')
            xh=np.concatenate(xs);yh=np.concatenate(ys)
            with np.load(BASE_MODEL.with_name('experience_terminal_draw_01.npz' if objective=='terminal_draw_01' else 'experience_inventory.npz'),allow_pickle=False) as base:
                rng=np.random.default_rng(42+len(included))
                ix=rng.choice(len(base['x']),min(6000,len(base['x'])),replace=False)
                xb=base['x'][ix];yb=base['y'][ix];xv=base['xv'];yv=base['yv']
            if human_only:
                x,y=xh,yh
            else:
                # Legacy mode: 25% human examples mixed with simulated experience.
                ih=rng.choice(len(xh),max(1,len(xb)//3),replace=True)
                x=np.concatenate([xb,xh[ih]]);y=np.concatenate([yb,yh[ih]])
            previous=Network(model_path(current['model']))
            mse_before=float(np.mean((previous.values(xv)-yv)**2))
            # Save the candidate with the best validation result among training steps.
            ps,history=fit(previous.parameters,x,y,xv,yv,epochs=12,rate=.0003,include_initial=False)
            name='aprendido-'+time.strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8]+'.npz'
            save(MODEL_FILES/name,ps)
            candidate=Network(MODEL_FILES/name)
            mse_after=float(np.mean((candidate.values(xv)-yv)**2))
            change=any(not np.array_equal(a,b) for a,b in zip(previous.parameters,ps))
            accept=change and mse_after<=mse_before*1.03
            report=dict(eligible_matches=len(files),archived_matches=len(all_training_files())-len(files),training_scope=current.get('training_scope',{}),human_only=human_only,objective=objective,family='inventory',model=name,previous_model=current['model'],human_matches=len(included),
                         human_examples=len(xh),sources=[dict(path=str(p),sha256=fingerprint(p)) for p in files if fingerprint(p) in included],mse_before=mse_before,mse_after=mse_after,
                         validation_mse=history,activated=accept,rejected=rejected)
            write_json((MODEL_FILES/name).with_suffix('.json'),report)
            write_json(ACTIVE,dict(model=name if accept else current['model'],processed=included,family='inventory',objective=objective,training_scope=current.get('training_scope',{}),human_only=human_only))
            message=(f'Learned from {len(included)} matches. Updated weights ready for the next match.' if accept
                     else f'Trained on {len(included)} matches; validation retained the previously accepted weights.')
            write_json(STATE,dict(state='ready',message=message,**report))
        except Exception as exc:
            write_json(STATE,dict(state='error',message='Learning did not finish: '+str(exc)))
            raise


if __name__=='__main__':learn()
