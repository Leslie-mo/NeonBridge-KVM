from threading import Lock


class ClientTracker:
    def __init__(self) -> None:
        self._active_clients = 0
        self._lock = Lock()

    def connect(self) -> int:
        with self._lock:
            self._active_clients += 1
            return self._active_clients

    def disconnect(self) -> int:
        with self._lock:
            self._active_clients = max(0, self._active_clients - 1)
            return self._active_clients

    def count(self) -> int:
        with self._lock:
            return self._active_clients
