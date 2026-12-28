"""Read-only developer inspection. This data is never passed to the policy."""
import importlib
import numpy as np
from .rules_v1 import card_info, card_rank


def describe_action(action):
    kind=action['kind']
    if kind=='blocked':return 'Claim blocked-game draw'
    if kind=='setup':
        return 'Keep face-up: '+', '.join(card_name(c) for c in action['face_up'])
    if kind=='play':return 'Play '+', '.join(card_name(c) for c in action['cards'])
    if kind=='blind':return f"Reveal face-down {action['index']+1}"
    if 'card' in action:return 'Pick up with '+card_name(action['card'])
    return 'Pick up pile'


def card_name(card):
    item=card_info(card)
    return item['name']+' of '+item['suit']


def play_and_explain(game, action):
    """Report only public cards from a move that emptied the pile."""
    actor = game.turn
    cards = action.get('cards', [])
    if action['kind'] == 'blind' and action in game.legal_actions():
        cards = [game.face_down[actor][action['index']]]
    size = len(game.pile) + len(cards)
    pickups = getattr(game, 'automatic_pickups', [])
    before = len(pickups)
    game.play(action)
    if game.pile or not cards:
        return None
    if len(pickups) > before:
        collector = pickups[-1]['player']
    elif game.turn != actor:
        # Failed blind reveal or an eight without a legal continuation.
        collector = actor
    else:
        collector = None
    return dict(actor=actor, played=[card_name(c) for c in cards], size=size,
                collector=collector, revealed=action['kind']=='blind')


def inspect_decision(game,network,index,played=None):
    view=game.observe(game.turn)
    actions=view['legal_actions']
    encode=importlib.import_module(type(network).__module__).inputs
    scores=network.values(np.stack([encode(view,a) for a in actions])).reshape(-1)
    eligible=[i for i,a in enumerate(actions) if a['kind']!='pickup'] or list(range(len(actions)))
    best=max(eligible,key=lambda i:float(scores[i]))
    rows=[dict(action=a,label=describe_action(a),score=float(scores[i]),eligible=i in eligible,
               selected=i==best,played=a==played) for i,a in enumerate(actions)]
    rows.sort(key=lambda r:r['score'],reverse=True)
    legal_cards={c for a in actions for c in a.get('cards',[])}
    source=list(view['hand']) if view['phase']=='hand' else list(view['face_up'][game.turn]) if view['phase']=='face_up' else []
    illegal=[card_name(c) for c in source if c not in legal_cards]
    return dict(index=index,phase=view['phase'],pending=played is None,
                played=describe_action(played) if played else 'Not played yet',
                hand=[card_name(c) for c in view['hand']],
                pile=[card_name(c) for c in view['pile'][-6:]],
                effective_rank=(game.pile_rank() if hasattr(game,'pile_rank') else card_rank(game.pile[-1]) if game.pile else None),
                options=rows,illegal=illegal)


def inspect_game(game_class,seed,deck,moves,network,model,rules):
    game=game_class(seed,deck)
    initial=[[card_name(c) for c in hand] for hand in game.hands]
    initial_faceup=[[card_name(c) for c in row] for row in game.face_up]
    prepared=None
    decisions=[]
    last_human=None
    for index,action in enumerate(moves):
        actor = game.turn
        decision = None
        if actor == 1 and action['kind'] != 'blocked':
            decision = inspect_decision(game, network, index, action)
            decision['last_human'] = last_human
            decisions.append(decision)
        was_preparing=getattr(game,'preparing',False)
        pickup_count=len(getattr(game,'automatic_pickups',[]))
        revealed = action['kind'] == 'blind'
        cards = [game.face_down[actor][action['index']]] if revealed else action.get('cards', [])
        outcome = play_and_explain(game, action)
        if cards:
            result = dict(index=index, actor=actor, revealed=revealed,
                          played=[card_name(c) for c in cards],
                          pile_after=[card_name(c) for c in game.pile],
                          outcome=outcome, next_player=None if game.finished else game.turn)
            if actor == 0:
                last_human = result
            elif decision is not None:
                decision['result'] = result
        for event in getattr(game,'automatic_pickups',[])[pickup_count:]:
            pickup = inspect_pickup(event, index)
            pickup['last_human'] = last_human
            if actor == 1 and cards:
                pickup['result'] = result
            decisions.append(pickup)
        if was_preparing and not getattr(game,'preparing',False):
            prepared=[[card_name(c) for c in hand] for hand in game.hands]
    if not game.finished and game.turn==1:
        decisions.append(dict(inspect_decision(game,network,len(moves)), last_human=last_human))
    start=getattr(game,'start_info',None)
    if start is None:
        start=dict(reason='Previous rules: the deal assigned the starting player without comparing hands.',winner=seed%2)
    return dict(seed=seed,deck=deck,rules=rules,model=model,variant=getattr(game,'variant',"classic"),three_mode=getattr(game,"three_mode","transparent"),discards=getattr(game,'discards',[]),initial=initial,initial_faceup=initial_faceup,
                prepared=prepared,current=[[card_name(c) for c in hand] for hand in game.hands],
                start=start,decisions=decisions,last_human=last_human,
                note='Actual state inspection. Opponent hands and hidden cards are not network inputs. Scores are not percentages.')


def inspect_pickup(event,index):
    """Mandatory rule event: no network call or fabricated score."""
    source=event['hand'] if event['phase']=='hand' else event['faceup']
    return dict(index=index,player=event['player'],automatic=True,phase=event['phase'],
        pending=False,played=describe_action(event['action']),
        hand=[card_name(c) for c in event['hand']],
        faceup=[card_name(c) for c in event['faceup']],
        pile=[card_name(c) for c in event['pile']],effective_rank=event['effective_rank'],
        illegal=[card_name(c) for c in source],
        options=[dict(action=event['action'],label=describe_action(event['action']),
                      score=None,eligible=True,selected=False,played=True)])
