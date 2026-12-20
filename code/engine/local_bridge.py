"""Local process entry point shared by the Godot games; no networking."""
import base64
import json
import sys


def main():
    try:
        game=sys.argv[1]
        if game=='setup':
            from engine.setup import procesar
        elif game=='brisca':
            from games.brisca.bridge import procesar
        elif game=='shithead':
            from games.shithead.bridge import procesar
        else:raise ValueError('Unknown game')
        request=json.loads(base64.b64decode(sys.argv[2],validate=True))
        print(json.dumps(procesar(request),ensure_ascii=False))
    except Exception as exc:
        print(json.dumps({'error':str(exc)},ensure_ascii=False))
        sys.exit(1)
