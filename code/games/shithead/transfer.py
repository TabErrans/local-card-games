"""Local, versioned JSON history exchange. No network or automatic training."""
import argparse
import hashlib
import json
from pathlib import Path
import time
import uuid

from engine.file_lock import exclusive
from . import history
from .replay import game_class
from .learning import escribir_json

FORMAT = 'local-cards-history'
VERSION = 1
IDENTITY = ('juego', 'reglas', 'baraja', 'variante', 'three_mode',
            'semilla', 'movimientos', 'modelo')
FIELDS = IDENTITY + ('ganador', 'resultado', 'difficulty', 'history_schema',
                    'created_utc', 'initial', 'actions', 'completed',
                    'training_eligible', 'automatic_discards', 'automatic_pickups')


def match_id(record):
    core = {key: record.get(key) for key in IDENTITY}
    return hashlib.sha256(json.dumps(core, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False).encode()).hexdigest()


def records():
    seen = set()
    for path in history.files():
        try:
            record = json.loads(path.read_text())
            identifier = match_id(record)
            if identifier not in seen:
                seen.add(identifier)
                yield record
        except (OSError, ValueError, TypeError, AttributeError):
            continue


def stats():
    result = dict(wins=0, losses=0, draws=0, incomplete=0, saved=0, scope='saved_history')
    for record in records():
        result['saved'] += 1
        winner = record.get('ganador')
        drawn = record.get('resultado') in ('bloqueo', 'tablas', 'empate')
        complete = record.get('completed', winner in (0, 1) or drawn)
        if not complete or (winner not in (0, 1) and not drawn):
            result['incomplete'] += 1
        elif drawn:
            result['draws'] += 1
        else:
            result['wins' if winner == 0 else 'losses'] += 1
    result['played'] = result['wins'] + result['losses'] + result['draws']
    return result


def export_history():
    # Keep exports outside the bounded history directory and retain originals.
    destination = history.ROOT.parent / 'exports'
    destination.mkdir(parents=True, exist_ok=True)
    name = 'shithead-history-' + time.strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:8] + '.json'
    matches = [{key: value for key, value in record.items() if key in FIELDS}
               for record in records()]
    payload = dict(format=FORMAT, version=VERSION,
                   created_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                   matches=[dict(id=match_id(record), record=record) for record in matches])
    path = destination / name
    escribir_json(path, payload)
    return dict(path=str(path), name=name, matches=len(matches), bytes=path.stat().st_size)


def validate_record(record):
    if record.get('juego') != 'shithead':
        raise ValueError('Not a Shithead match')
    model = record.get('modelo')
    if not isinstance(model, str) or not model or Path(model).name != model or '\\' in model:
        raise ValueError('Invalid opponent model identifier')
    if type(record.get('semilla')) is not int:
        raise ValueError('Invalid seed')
    moves = record.get('movimientos')
    if not isinstance(moves, list) or len(moves) > 10000:
        raise ValueError('Invalid action list')
    cls = game_class(record['reglas'], record.get('variante', 'classic'), record.get('three_mode', 'transparent'))
    game = cls(record['semilla'], record.get('baraja', 'francesa'))
    for action in moves:
        game.jugar(action)
    if not game.terminada or game.ganador != record.get('ganador'):
        raise ValueError('Match is unfinished or its result does not match replay')
    if getattr(game, 'bloqueada', False) != (record.get('resultado') == 'bloqueo'):
        raise ValueError('Draw result does not match replay')
    cleaned = {key: value for key, value in record.items() if key in FIELDS}
    # Rebuild derived data rather than trusting supplied hands/action annotations.
    enriched = history.enrich(cleaned, cls)
    enriched['created_utc'] = record.get('created_utc', enriched['created_utc'])
    return enriched


def import_history(source):
    source = Path(source)
    if source.stat().st_size > 128 * 1024 * 1024:
        raise ValueError('Import exceeds 128 MiB; split it into smaller batches')
    document = json.loads(source.read_text())
    if document.get('format') != FORMAT or document.get('version') != VERSION:
        raise ValueError('Unsupported history format')
    entries = document.get('matches')
    if not isinstance(entries, list) or len(entries) > 10000:
        raise ValueError('Invalid match count')
    # Validate the entire file before writing anything.
    validated = []
    for entry in entries:
        record = entry['record']
        if entry.get('id') != match_id(record):
            raise ValueError('Match identity mismatch')
        validated.append((entry['id'], validate_record(record)))
    result = dict(imported=0, duplicates=0, omitted_capacity=0)
    with exclusive(history.ROOT / 'history.lock'):
        known = {match_id(record) for record in records()}
        current = history.status()
        used = current['used_bytes']
        limit = current['limit_mib'] * 1024 * 1024
        for identifier, record in validated:
            if identifier in known:
                result['duplicates'] += 1
                continue
            data = json.dumps(record, ensure_ascii=False, indent=2).encode()
            if used + len(data) > limit:
                result['omitted_capacity'] += 1
                continue
            destination = history.ROOT / record['reglas'] / 'matches' / ('imported-' + identifier + '.json')
            escribir_json(destination, record)
            known.add(identifier)
            used += len(data)
            result['imported'] += 1
    # No weights, model metadata, training scope or active model are changed.
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['export', 'import', 'stats'])
    parser.add_argument('file', nargs='?')
    args = parser.parse_args()
    if args.action == 'import' and not args.file:
        parser.error('import requires a file')
    result = import_history(args.file) if args.action == 'import' else export_history() if args.action == 'export' else stats()
    print(json.dumps(result, ensure_ascii=False, indent=2))
