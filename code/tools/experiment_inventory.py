"""Train an isolated inventory-aware policy and compare it with the unchanged base."""
import json,sys,time,uuid,hashlib
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from games.shithead.network import Network as BaseNetwork,BASE_MODEL
from games.shithead.network_inventory import Network,inputs
from games.shithead.training import generate,fit,save
from games.shithead.dataset import match_examples
from games.shithead.learning import training_files
from games.shithead.comparison import run,status

def main():
    root=Path('reports')/('inventory-'+time.strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:6])
    root.mkdir(parents=True,exist_ok=False)
    files=training_files();sources=[];xs=[];ys=[]
    for path in files:
        raw=path.read_bytes();d=json.loads(raw)
        x,y=match_examples(d['seed'],d['moves'],d.get('deck','french'),d.get('variant','classic'),d.get('three_mode','transparent'),rules=d['rules'],encoder=inputs)
        xs.append(x);ys.append(y);sources.append(dict(path=str(path),sha256=hashlib.sha256(raw).hexdigest()))
    print('Generating current-rule experience, 2000 training / 500 validation games',flush=True)
    x,y,train_stats=generate(940000,2000,40000,encoder=inputs)
    xv,yv,val_stats=generate(950000,500,20000,encoder=inputs)
    human_x=np.concatenate(xs);human_y=np.concatenate(ys)
    rng=np.random.default_rng(42);idx=rng.choice(len(human_x),len(x)//3,replace=True)
    x=np.concatenate([x,human_x[idx]]);y=np.concatenate([y,human_y[idx]])
    base=BaseNetwork();parameters=[p.copy() for p in base.parameters]
    parameters[0]=np.concatenate([parameters[0],np.zeros((26,32),dtype=np.float32)])
    print('Training 78-input network, 40 epochs',flush=True)
    weights,history=fit(parameters,x,y,xv,yv,epochs=40,rate=.0003,include_initial=False)
    model=(root/'inventory.npz').resolve();save(model,weights)
    report=dict(feature_count=78,epochs=40,best_epoch=int(np.argmin(history[1:]))+1,
                training=train_stats,validation=val_stats,human_games=len(files),human_examples=len(human_x),
                sources=sources,mse=history,model=str(model),base_sha256=hashlib.sha256(BASE_MODEL.read_bytes()).hexdigest(),
                automatic_activation=False,notes='25% human examples; remainder simulated. Added own-source and retained-known rank counts; no opponent hidden identities or deck order.')
    (root/'training.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print('Comparing 1000 paired-seat games with unchanged base',flush=True)
    run(candidate_path=model,human_count=len(files),candidate_class=Network)
    result=status();(root/'comparison.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps(dict(report=str(root),training=report,comparison=result),ensure_ascii=False),flush=True)
if __name__=='__main__':main()
