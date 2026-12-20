"""Local process bridge, without sockets or networking. Accepts JSON as an argument.

Godot retains the seed and moves. Each request rebuilds and validates the
engine state and performs at most one new move.
"""
import base64
from engine import serialization as json
from pathlib import Path
import sys
from games.brisca.rules import Game
from games.brisca.network import Network
from games.brisca.export import engine_card

ROOT=Path(__file__).resolve().parents[2]
MODEL=Path(__file__).parent/'modelo_10000.npz'


def process(request, save=True):
    seed=int(request['seed'])
    moves=[[int(j),suit,int(value)] for j,suit,value in request.get('moves',[])]
    if len(moves)>40: raise ValueError('Too many moves')
    p=Game(seed)
    table=[]; message='Your turn: select a card from your hand.'
    def apply(player, suit, value):
        nonlocal table,message
        view=p.observe(player)
        card=next((c for c in view.hand if c.suit.value==suit and c.rank.number==value),None)
        if card is None: raise ValueError('Invalid card')
        table=[dict(player=j,card=engine_card(c)) for j,c in view.table]
        table.append(dict(player=player,card=engine_card(card)))
        trick=p.play(player,card)
        name='You' if player==0 else 'The neural player'
        message=f'{name}: {card}.'
        if trick:
            message+=f" {'You win' if trick.winner==0 else 'The neural player wins'} the trick: +{trick.points} points."
    for move in moves:
        apply(*move)
    action=request.get('action','state')
    if action=='play':
        if p.turn!=0: raise ValueError("It is the neural player's turn")
        info=request['card']
        apply(0,info['suit'],int(info['value']))
        moves.append([0,info['suit'],int(info['value'])])
    elif action=='agent':
        if p.turn!=1: raise ValueError('It is your turn')
        card=Network(MODEL).choose(p.observe(1))
        apply(1,card.suit.value,card.rank.number)
        moves.append([1,card.suit.value,card.rank.number])
    elif action!='state': raise ValueError('Unknown action')
    if p.finished:
        message+=' '+('Tie.' if p.winner is None else 'You won!' if p.winner==0 else 'The neural player wins.')
        if save:
            directory=Path(__file__).parent/'data/human_games';directory.mkdir(parents=True,exist_ok=True)
            try:
                with (directory/f'partida-{seed}.json').open('x') as f:
                    json.dump(dict(seed=seed,moves=moves,points=p.points,model=MODEL.name),f)
            except FileExistsError:
                pass
    view=p.observe(0)
    return dict(moves=moves,hand=[engine_card(c) for c in view.hand],
                opponent_cards=len(p.observe(1).hand),points=p.points,table=table,
                trump=str(p.trump_card),stock=view.cards_to_draw,
                tricks=len(view.history),turn=p.turn,finished=p.finished,message=message)


if __name__=='__main__':
    try:
        print(json.dumps(process(json.loads(base64.b64decode(sys.argv[1], validate=True))),ensure_ascii=False))
    except (ValueError,KeyError,StopIteration,FileNotFoundError) as exc:
        print(json.dumps({'error':str(exc)},ensure_ascii=False))
        sys.exit(1)
