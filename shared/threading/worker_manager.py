from __future__ import annotations

import threading

from shared.logging.logger import get_logger
from shared.threading.worker import BackgroundWorker, WorkerState

logger = get_logger(__name__)


class WorkerLifecycleManager:
    """Central registry for background workers — prevents duplicate thread spawning."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._workers: dict[str, BackgroundWorker] = {}

    def is_running(self, name: str) -> bool:
        with self._lock:
            worker = self._workers.get(name)
            return worker is not None and worker.state == WorkerState.RUNNING and worker.is_alive

    def start(self, name: str, target, interval_seconds: float) -> None:
        with self._lock:
            existing = self._workers.get(name)
            if existing and existing.state == WorkerState.RUNNING and existing.is_alive:
                logger.debug("Worker already running: %s", name)
                return
            if existing:
                existing.stop(timeout=3.0)

            worker = BackgroundWorker(
                name=name,
                target=target,
                interval_seconds=interval_seconds,
            )
            worker.start()
            self._workers[name] = worker
            logger.info("Worker started: %s (interval=%ss)", name, interval_seconds)

    def stop(self, name: str, timeout: float = 5.0) -> None:
        with self._lock:
            worker = self._workers.pop(name, None)
        if worker is not None:
            worker.stop(timeout=timeout)

    def stop_all(self, timeout: float = 5.0) -> None:
        with self._lock:
            names = list(self._workers.keys())
        for name in names:
            self.stop(name, timeout=timeout)
