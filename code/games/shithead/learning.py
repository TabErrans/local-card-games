"""Aprendizaje incremental local: versiones nuevas, modelos antiguos intactos."""
import contextlib
from engine.file_lock import exclusive
import hashlib
import json
from pathlib import Path
import time
import uuid
import numpy as np
from .dataset import ejemplos_partida,COMPATIBLE_RULES
from .network import BASE,MODELO_BASE
from .network_inventory import Red,entradas
from .training import ajustar,guardar

DATOS=BASE/'data'/'blocked-faceup-v8'
PARTIDAS=DATOS/'matches'
MODELOS=BASE/'models'/'blocked-faceup-v8'
ACTIVO=DATOS/'activo.json'
ESTADO=DATOS/'aprendizaje.json'


def escribir_json(ruta,valor):
    ruta.parent.mkdir(parents=True,exist_ok=True)
    temporal=ruta.with_name(ruta.name+'.'+uuid.uuid4().hex+'.tmp')
    temporal.write_text(json.dumps(valor,ensure_ascii=False,indent=2))
    temporal.replace(ruta)


def activo():
    previous=json.loads(ACTIVO.read_text()) if ACTIVO.exists() else None
    if previous and previous.get('family')=='inventory':return previous
    return dict(modelo='estratega_v1',procesadas=[],family='inventory',legacy_active=previous)


def ruta_modelo(nombre):
    if nombre=='taberrans_v1':return BASE/'models'/'taberrans_v1.npz'
    if nombre=='inicial':return MODELO_BASE
    if nombre=='estratega_v1':return BASE/'models'/'estratega_v1.npz'
    if not nombre.startswith('aprendido-') or Path(nombre).name!=nombre or not nombre.endswith('.npz'):
        raise ValueError('Nombre de modelo no válido')
    return MODELOS/nombre


def estado():
    if ESTADO.exists():return json.loads(ESTADO.read_text())
    return dict(estado='listo',mensaje='Aprenderé al terminar tu primera partida.')


def huella(ruta):return hashlib.sha256(ruta.read_bytes()).hexdigest()


def all_training_files():
    files=list(PARTIDAS.glob('*.json'))
    for rules in COMPATIBLE_RULES:
        if rules!=DATOS.name:
            files.extend((DATOS.parent/rules/'matches').glob('*.json'))
    return sorted(set(files))


def model_in_scope(name,root):
    seen=set()
    while name and name not in seen:
        if name==root:return True
        seen.add(name)
        try:
            metadata=json.loads(ruta_modelo(name).with_suffix('.json').read_text())
        except (ValueError,OSError):return False
        name=metadata.get('modelo_anterior')
    return False


def training_files():
    files=all_training_files()
    root=activo().get('training_scope',{}).get('root_model')
    if not root:return files
    eligible=[];models={}
    for path in files:
        try:record=json.loads(path.read_text())
        except (OSError,ValueError):continue
        name=record.get('modelo')
        if name not in models:models[name]=model_in_scope(name,root)
        if record.get('juego')=='shithead' and models[name]:eligible.append(path)
    return eligible


def aprender():
    DATOS.mkdir(parents=True,exist_ok=True);PARTIDAS.mkdir(exist_ok=True);MODELOS.mkdir(parents=True,exist_ok=True)
    # Cada final de partida encola un proceso; solo uno entrena a la vez.
    with exclusive(DATOS/'aprendizaje.lock'):
        actual=activo();archivos=training_files()
        objective=actual.get('objective','progress')
        human_only=actual.get('human_only',False)
        if actual.get('legacy_active'):
            archive=DATOS/'archive'/('active-before-inventory-'+uuid.uuid4().hex+'.json')
            escribir_json(archive,actual['legacy_active'])
        pendientes=[p for p in archivos if huella(p) not in actual.get('procesadas',[])]
        if not pendientes:return
        escribir_json(ESTADO,dict(estado='entrenando',mensaje='Aprendiendo de tus partidas en este ordenador…'))
        try:
            xs=[];ys=[];incluidas=[];rechazadas=[]
            for archivo in archivos:
                try:
                    partida=json.loads(archivo.read_text())
                    if partida.get('juego')!='shithead' or partida.get('reglas') not in COMPATIBLE_RULES:
                        raise ValueError('Reglas distintas')
                    x,y=ejemplos_partida(partida['semilla'],partida['movimientos'],partida.get('baraja','francesa'),partida.get('variante','classic'),partida.get('three_mode','transparent'),rules=partida['reglas'],encoder=entradas,objective=objective)
                    xs.append(x);ys.append(y);incluidas.append(huella(archivo))
                except (ValueError,KeyError,TypeError) as exc:
                    rechazadas.append(dict(archivo=archivo.name,error=str(exc)))
            if not xs:raise ValueError('No hay partidas completas válidas para aprender')
            xh=np.concatenate(xs);yh=np.concatenate(ys)
            with np.load(MODELO_BASE.with_name('experience_terminal_draw_01.npz' if objective=='terminal_draw_01' else 'experience_inventory.npz'),allow_pickle=False) as base:
                rng=np.random.default_rng(42+len(incluidas))
                ix=rng.choice(len(base['x']),min(6000,len(base['x'])),replace=False)
                xb=base['x'][ix];yb=base['y'][ix];xv=base['xv'];yv=base['yv']
            if human_only:
                x,y=xh,yh
            else:
                # Legacy mode: 25% human examples mixed with simulated experience.
                ih=rng.choice(len(xh),max(1,len(xb)//3),replace=True)
                x=np.concatenate([xb,xh[ih]]);y=np.concatenate([yb,yh[ih]])
            anterior=Red(ruta_modelo(actual['modelo']))
            mse_antes=float(np.mean((anterior.valores(xv)-yv)**2))
            # Guarda el candidato con mejor validación entre los pasos entrenados.
            ps,historial=ajustar(anterior.parametros,x,y,xv,yv,epocas=12,tasa=.0003,include_initial=False)
            nombre='aprendido-'+time.strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8]+'.npz'
            guardar(MODELOS/nombre,ps)
            candidato=Red(MODELOS/nombre)
            mse_despues=float(np.mean((candidato.valores(xv)-yv)**2))
            cambio=any(not np.array_equal(a,b) for a,b in zip(anterior.parametros,ps))
            aceptar=cambio and mse_despues<=mse_antes*1.03
            informe=dict(partidas_elegibles=len(archivos),partidas_archivadas=len(all_training_files())-len(archivos),training_scope=actual.get('training_scope',{}),human_only=human_only,objective=objective,family='inventory',modelo=nombre,modelo_anterior=actual['modelo'],partidas_humanas=len(incluidas),
                         ejemplos_humanos=len(xh),sources=[dict(path=str(p),sha256=huella(p)) for p in archivos if huella(p) in incluidas],mse_antes=mse_antes,mse_despues=mse_despues,
                         mse_validacion=historial,activado=aceptar,rechazadas=rechazadas)
            escribir_json((MODELOS/nombre).with_suffix('.json'),informe)
            escribir_json(ACTIVO,dict(modelo=nombre if aceptar else actual['modelo'],procesadas=incluidas,family='inventory',objective=objective,training_scope=actual.get('training_scope',{}),human_only=human_only))
            mensaje=(f'Aprendido de {len(incluidas)} partidas. Nuevo modelo para la próxima partida.' if aceptar
                     else f'Entrenadas {len(incluidas)} partidas; se conserva el modelo anterior por validación.')
            escribir_json(ESTADO,dict(estado='listo',mensaje=mensaje,**informe))
        except Exception as exc:
            escribir_json(ESTADO,dict(estado='error',mensaje='No se completó el aprendizaje: '+str(exc)))
            raise


if __name__=='__main__':aprender()
