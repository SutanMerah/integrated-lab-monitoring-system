from __future__ import annotations

import threading
from dataclasses import dataclass
from enum import Enum, auto
from typing import Callable

from shared.logging.logger import get_logger

logger = get_logger(__name__)


class WorkerState(Enum):
    IDLE = auto()
    RUNNING = auto()
    STOPPING = auto()
    STOPPED = auto()


@dataclass
class BackgroundWorker:
    """
    Daemon background thread wrapper for heartbeat / polling loops (future phases).

    Tkinter widgets must not be touched from this thread; use UiDispatcher instead.
    """

    name: str
    target: Callable[[threading.Event], None]
    interval_seconds: float = 1.0

    def __post_init__(self) -> None:
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None
        self._state = WorkerState.IDLE
        self._state_lock = threading.Lock()

    @property
    def state(self) -> WorkerState:
        with self._state_lock:
            return self._state

    @property
    def is_alive(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self) -> None:
        with self._state_lock:
            if self._thread and self._thread.is_alive():
                return
            self._stop_event.clear()
            self._state = WorkerState.RUNNING
            self._thread = threading.Thread(
                target=self._run,
                name=self.name,
                daemon=True,
            )
            self._thread.start()
            logger.debug("Background worker started: %s", self.name)

    def stop(self, timeout: float | None = 5.0) -> None:
        with self._state_lock:
            self._state = WorkerState.STOPPING
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=timeout)
        with self._state_lock:
            self._state = WorkerState.STOPPED
            logger.debug("Background worker stopped: %s", self.name)

    def _run(self) -> None:
        try:
            self.target(self._stop_event)
        except Exception:
            logger.exception("Unhandled error in worker %s", self.name)
        finally:
            with self._state_lock:
                self._state = WorkerState.STOPPED
