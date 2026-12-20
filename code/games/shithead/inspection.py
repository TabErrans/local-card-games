"""Read-only developer inspection. This data is never passed to the policy."""
import importlib
import numpy as np
from .rules_v1 import ficha, rango


def describe_action(action):
    kind=action['tipo']
    if kind=='bloqueo':return 'Terminar en bloqueo'
    if kind=='preparar':
        return 'Dejar visibles: '+', '.join(card_name(c) for c in action['visibles'])
    if kind=='jugar':return 'Jugar '+', '.join(card_name(c) for c in action['cartas'])
    if kind=='ciega':return f"Revelar oculta {action['indice']+1}"
    if 'carta' in action:return 'Recoger con '+card_name(action['carta'])
    return 'Recoger montón'


def card_name(card):
    item=ficha(card)
    return item['nombre']+' de '+item['palo']


def inspect_decision(game,network,index,played=None):
    view=game.observar(game.turno)
    actions=view['legales']
    encode=importlib.import_module(type(network).__module__).entradas
    scores=network.valores(np.stack([encode(view,a) for a in actions])).reshape(-1)
    eligible=[i for i,a in enumerate(actions) if a['tipo']!='recoger'] or list(range(len(actions)))
    best=max(eligible,key=lambda i:float(scores[i]))
    rows=[dict(action=a,label=describe_action(a),score=float(scores[i]),eligible=i in eligible,
               selected=i==best,played=a==played) for i,a in enumerate(actions)]
    rows.sort(key=lambda r:r['score'],reverse=True)
    legal_cards={c for a in actions for c in a.get('cartas',[])}
    source=list(view['mano']) if view['fase']=='mano' else list(view['visibles'][game.turno]) if view['fase']=='visibles' else []
    illegal=[card_name(c) for c in source if c not in legal_cards]
    return dict(index=index,phase=view['fase'],pending=played is None,
                played=describe_action(played) if played else 'Todavía no jugada',
                hand=[card_name(c) for c in view['mano']],
                pile=[card_name(c) for c in view['monton'][-6:]],
                effective_rank=(game.valor_monton() if hasattr(game,'valor_monton') else rango(game.monton[-1]) if game.monton else None),
                options=rows,illegal=illegal)


def inspect_game(game_class,seed,deck,moves,network,model,rules):
    game=game_class(seed,deck)
    initial=[[card_name(c) for c in hand] for hand in game.manos]
    initial_faceup=[[card_name(c) for c in row] for row in game.visibles]
    prepared=None
    decisions=[]
    for index,action in enumerate(moves):
        if game.turno==1 and action['tipo']!='bloqueo':decisions.append(inspect_decision(game,network,index,action))
        was_preparing=getattr(game,'preparando',False)
        pickup_count=len(getattr(game,'automatic_pickups',[]))
        game.jugar(action)
        for event in getattr(game,'automatic_pickups',[])[pickup_count:]:
            decisions.append(inspect_pickup(event,index))
        if was_preparing and not getattr(game,'preparando',False):
            prepared=[[card_name(c) for c in hand] for hand in game.manos]
    if not game.terminada and game.turno==1:
        decisions.append(inspect_decision(game,network,len(moves)))
    start=getattr(game,'start_info',None)
    if start is None:
        start=dict(reason='Reglas anteriores: el reparto asignaba quién empezaba; no se comparaban las manos.',winner=seed%2)
    return dict(seed=seed,rules=rules,model=model,variante=getattr(game,"variante","classic"),three_mode=getattr(game,"three_mode","transparent"),descartes=getattr(game,"descartes",[]),initial=initial,initial_faceup=initial_faceup,
                prepared=prepared,current=[[card_name(c) for c in hand] for hand in game.manos],
                start=start,decisions=decisions,
                note='Inspección del estado real. Las manos rivales y las cartas ocultas no se añaden a las entradas de la red. Los valores no son porcentajes.')


def inspect_pickup(event,index):
    """Mandatory rule event: no network call or fabricated score."""
    source=event['hand'] if event['phase']=='mano' else event['faceup']
    return dict(index=index,player=event['player'],automatic=True,phase=event['phase'],
        pending=False,played=describe_action(event['action']),
        hand=[card_name(c) for c in event['hand']],
        faceup=[card_name(c) for c in event['faceup']],
        pile=[card_name(c) for c in event['pile']],effective_rank=event['effective_rank'],
        illegal=[card_name(c) for c in source],
        options=[dict(action=event['action'],label=describe_action(event['action']),
                      score=None,eligible=True,selected=False,played=True)])
