"""One local worker for Android: embedded Python cannot launch subprocesses."""
from concurrent.futures import ThreadPoolExecutor
import threading

_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix='cards-local')
_lock = threading.RLock()
_pending = {}


def submit(name, callback):
    with _lock:
        previous = _pending.get(name)
        if previous is not None and not previous.done():
            # A second completed match must be learned after the current snapshot.
            if name == 'learning':
                previous.add_done_callback(lambda _: submit(name, callback))
            return False
        _pending[name] = _executor.submit(callback)
        return True
