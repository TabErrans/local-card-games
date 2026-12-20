"""Convert completed matches to examples with outcome and progress targets."""
import numpy as np
from .rules import Game, RULES
from .rules_v6 import Game as GameV6
from .rules_v7 import Game as GameV7

COMPATIBLE_RULES=(RULES,"automatic-pickup-v7","seven-inclusive-v6")
from .network import inputs


def match_examples(seed,moves,kind='french',variant="classic",three_mode="transparent",rules=RULES,encoder=inputs,objective="progress"):
    if objective not in ("progress","terminal_draw_01"):raise ValueError("Unknown training objective")
    if rules not in COMPATIBLE_RULES:raise ValueError('Unsupported training rules')
    if rules=='seven-inclusive-v6':p=GameV6(seed,kind,variant)
    else:
        cls=GameV7 if rules=='automatic-pickup-v7' else Game
        p=cls(seed,kind,variant,three_mode=three_mode)
    trajectories=[[],[]]
    for a in moves:
        if a['kind']=='blocked':
            p.play(a)
            continue
        j=p.turn;v=p.observe(j);before=p.remaining(j)
        x=encoder(v,a);p.play(a)
        # Own progress. Win/loss is included only when the match ends.
        reward=.04*(before-p.remaining(j))
        trajectories[j].append((x,reward))
    if not p.finished: raise ValueError('Only completed matches are used for training')
    xs=[];ys=[]
    for j,trajectory in enumerate(trajectories):
        return_value=(-.1 if objective=='terminal_draw_01' else 0.0) if getattr(p,'blocked',False) else 1.0 if p.winner==j else -1.0
        for x,reward in reversed(trajectory):
            if objective=="progress":return_value=reward+.97*return_value
            xs.append(x);ys.append(return_value)
            if objective=="terminal_draw_01":return_value*=.97
    return np.array(xs,dtype=np.float32),np.array(ys,dtype=np.float32)[:,None]
