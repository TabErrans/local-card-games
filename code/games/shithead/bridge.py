"""Proceso local para Godot. No contiene comunicaciones de red."""
import base64
import json
import os
from pathlib import Path
import subprocess
import sys
import uuid
from functools import partial
from .rules import Partida,ficha,RULES
from .rules_v1 import Partida as PartidaV1
from .rules_v2 import Partida as PartidaV2
from .rules_v7 import Partida as PartidaV7
from .rules_v6 import Partida as PartidaV6
from .rules_v5 import Partida as PartidaV5
from .network_v5 import Red as NetworkV5
from .rules_v4 import Partida as PartidaV4
from .network_v4 import Red as NetworkV4
from .rules_v3 import Partida as PartidaV3
from .network_v3 import Red as NetworkV3
from .network_v2 import Red as PreviousNetwork
from .network_inventory import Red as InventoryNetwork
from .network import Red,BASE,load_policy
from .learning import activo,estado,ruta_modelo,DATOS,PARTIDAS,ESTADO,escribir_json

ROOT=BASE.parents[1]


def preparar_modelo(semilla,difficulty="adaptive"):
    if difficulty not in ("easy","hard","adaptive"):raise ValueError("Unknown difficulty")
    carpeta=DATOS/'sessions';carpeta.mkdir(parents=True,exist_ok=True)
    ruta=carpeta/f'{semilla}.json'
    try:
        with ruta.open('x') as f:json.dump(dict(modelo='inicial' if difficulty=='easy' else 'estratega_v1' if difficulty=='hard' else activo()['modelo'],difficulty=difficulty),f)
    except FileExistsError:pass
    return json.loads(ruta.read_text())['modelo']


def iniciar_aprendizaje():
    if os.environ.get('CARDS_ANDROID')=='1':
        from engine.mobile_tasks import submit
        from .learning import aprender
        submit('learning',aprender)
        return
    if estado().get('estado')!='entrenando':
        escribir_json(ESTADO,dict(estado='pendiente',mensaje='Partida guardada. Preparando el aprendizaje local…'))
    logs=DATOS/'logs';logs.mkdir(parents=True,exist_ok=True)
    with (logs/(uuid.uuid4().hex+'.log')).open('x') as log:
        entorno=os.environ.copy();entorno['OPENBLAS_NUM_THREADS']='1'
        subprocess.Popen([sys.executable,'-m','games.shithead.learning'],cwd=ROOT,
                         stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,
                         env=entorno,start_new_session=True)


def normalizar(a):
    r=dict(a)
    for campo in ('cartas','visibles'):
        if campo in r:r[campo]=sorted(int(c) for c in r[campo])
    for k in ('indice','carta'):
        if k in r:r[k]=int(r[k])
    return r


def procesar(peticion,guardar=True):
    if peticion.get('accion') in ('player_stats', 'history_export'):
        from .transfer import stats, export_history
        return stats() if peticion['accion']=='player_stats' else export_history()
    reglas=peticion.get('reglas',RULES)
    if reglas not in (RULES,'automatic-pickup-v7','base-v1','seven-eight-v2','initial-swap-v3','transparent-start-v4','four-in-hand-v5','seven-inclusive-v6'):raise ValueError('Versión de reglas desconocida')
    if peticion.get('accion')=='ranking':return json.loads((BASE/'models'/'model_ranking.json').read_text())
    if peticion.get('accion')=='aprendizaje':return estado()
    if peticion.get('accion') in ('history','history_limit'):
        from .history import status,configure
        return configure(peticion.get('capacity',peticion.get('limit_mib'))) if peticion['accion']=='history_limit' else status()
    if peticion.get('accion') in ('compare_start','compare_status'):
        from .comparison import start,status
        return start() if peticion['accion']=='compare_start' else status()
    semilla=int(peticion['semilla']);movimientos=[normalizar(a) for a in peticion.get('movimientos',[])]
    tipo=peticion.get('baraja','francesa')
    variante=peticion.get('variante','classic')
    three_mode=peticion.get('three_mode','transparent')
    clase={'automatic-pickup-v7':partial(PartidaV7,variante=variante,three_mode=three_mode),RULES:partial(Partida,variante=variante,three_mode=three_mode),'seven-inclusive-v6':partial(PartidaV6,variante=variante),'four-in-hand-v5':partial(PartidaV5,variante=variante),'transparent-start-v4':PartidaV4,'base-v1':PartidaV1,'seven-eight-v2':PartidaV2,'initial-swap-v3':PartidaV3}[reglas]
    p=clase(semilla,tipo)
    for a in movimientos:p.jugar(a)
    difficulty=peticion.get('difficulty','adaptive')
    if difficulty not in ('easy','hard','adaptive'):raise ValueError('Unknown difficulty')
    default_model='estratega_v1' if difficulty=='hard' else 'inicial'
    nombre=preparar_modelo(semilla,difficulty) if guardar and reglas==RULES else peticion.get('modelo',default_model)
    if guardar and reglas==RULES:
        session=json.loads((DATOS/'sessions'/f'{semilla}.json').read_text())
        difficulty=session.get('difficulty','hard' if nombre=='estratega_v1' else 'easy' if nombre=='inicial' else 'adaptive')
    modelo_ruta=ruta_modelo(nombre)
    if reglas!=RULES:
        data_root=BASE/'data' if reglas=='base-v1' else BASE/'data'/reglas
        sesion=data_root/'sessions'/f'{semilla}.json'
        nombre=json.loads(sesion.read_text())['modelo'] if sesion.exists() else 'inicial'
        if nombre=='inicial':
            modelo_ruta=BASE/'modelo_mixto.npz' if reglas=='base-v1' else BASE/'models'/('initial_v2.npz' if reglas=='seven-eight-v2' else 'initial_v3.npz' if reglas=='initial-swap-v3' else 'initial_v4.npz' if reglas=='transparent-start-v4' else 'initial_v5.npz' if reglas=='four-in-hand-v5' else 'initial_v6.npz')
        else:
            modelo_ruta=(BASE/'models' if reglas=='base-v1' else BASE/'models'/reglas)/nombre
    accion=peticion.get('accion','estado')
    revelation=None
    def apply_action(action):
        nonlocal revelation
        if action.get('tipo')=='ciega':
            if action not in p.legales():raise ValueError('Jugada no válida en este turno')
            card=p.ocultas[p.turno][action['indice']]
            revelation=dict(jugador=p.turno,indice=action['indice'],carta=ficha(card),
                            recoge=not p.supera(card),monton=[ficha(c) for c in p.monton]+[ficha(card)])
        p.jugar(action)
        movimientos.append(action)
    if accion=='developer':
        from .inspection import inspect_game
        policy=(load_policy if reglas in (RULES,"automatic-pickup-v7","seven-inclusive-v6") else NetworkV5 if reglas=="four-in-hand-v5" else NetworkV4 if reglas=="transparent-start-v4" else NetworkV3 if reglas=="initial-swap-v3" else PreviousNetwork)(modelo_ruta)
        return inspect_game(clase,semilla,tipo,movimientos,policy,nombre,reglas)
    if accion=='jugar':
        if p.turno!=0:raise ValueError('Es el turno de la red')
        a=normalizar(peticion['jugada']);apply_action(a)
    elif accion=='bloqueo':
        if reglas!=RULES:raise ValueError('Esta versión no admite declarar bloqueo')
        a=dict(tipo='bloqueo');p.jugar(a);movimientos.append(a)
    elif accion=='agente':
        if p.turno!=1:raise ValueError('Es tu turno')
        a=(load_policy if reglas in (RULES,"automatic-pickup-v7","seven-inclusive-v6") else NetworkV5 if reglas=="four-in-hand-v5" else NetworkV4 if reglas=="transparent-start-v4" else NetworkV3 if reglas=="initial-swap-v3" else PreviousNetwork)(modelo_ruta).elegir(p.observar(1));apply_action(a)
    elif accion!='estado':raise ValueError('Acción desconocida')
    history_result=None
    if p.terminada and guardar:
        destino=PARTIDAS if reglas==RULES else (BASE/'data' if reglas=='base-v1' else BASE/'data'/reglas)/'matches'
        destino.mkdir(parents=True,exist_ok=True)
        registro=dict(juego='shithead',reglas=reglas,baraja=tipo,variante=variante,three_mode=three_mode,semilla=semilla,movimientos=movimientos,
                      ganador=p.ganador,resultado='bloqueo' if getattr(p,'bloqueada',False) else 'victoria',modelo=nombre,difficulty=difficulty)
        from .history import save,enrich
        history_result=save(enrich(registro,clase),destino)
        if history_result['new'] and reglas==RULES:iniciar_aprendizaje()
    v=p.observar(0)
    return dict(difficulty=difficulty,opponent_name="Adaptativo · Estratega" if difficulty=="adaptive" and reglas==RULES and (nombre=="estratega_v1" or load_policy(modelo_ruta).parametros[0].shape[0]==78) else "Estratega" if nombre=="estratega_v1" else "Base" if nombre=="inicial" else "Adaptativo",history=history_result,variante=variante,three_mode=three_mode,descartes=getattr(p,'descartes',[]),preparando=v.get('preparando',False),preparadas=v.get('preparadas',(True,True)),reglas=reglas,baraja=tipo,movimientos=movimientos,mano=[ficha(c) for c in v['mano']],
                visibles=[[ficha(c) for c in fila] for fila in v['visibles']],
                ocultas=v['ocultas'],mano_rival=v['mano_rival'],
                monton=[ficha(c) for c in v['monton'][-4:]],monton_completo=[ficha(c) for c in v['monton']],tam_monton=len(v['monton']),
                mazo=v['mazo'],quemadas=len(v['quemadas']),turno=p.turno,fase=v['fase'],
                legales=v['legales'],terminada=p.terminada,ganador=p.ganador,mensaje=p.mensaje,bloqueada=getattr(p,'bloqueada',False),repetitions=v.get('repetitions',0),can_claim_block=v.get('can_claim_block',False),
                restantes=v['restantes'],modelo=nombre,aprendizaje=estado(),revelacion=revelation)


if __name__=='__main__':
    try:
        peticion=json.loads(base64.b64decode(sys.argv[1],validate=True))
        print(json.dumps(procesar(peticion),ensure_ascii=False))
    except Exception as exc:
        print(json.dumps(dict(error=str(exc)),ensure_ascii=False));sys.exit(1)
