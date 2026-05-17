from __future__ import annotations

import queue
import tkinter as tk
from collections.abc import Callable
from typing import Any


class UiDispatcher:
    """
    Marshals callbacks from background threads onto the Tkinter main thread.

    Usage: instantiate with root window, call `poll()` from a periodic `after()`.
    """

    def __init__(self, root: tk.Misc) -> None:
        self._root = root
        self._queue: queue.Queue[Callable[[], None]] = queue.Queue()

    def dispatch(self, callback: Callable[[], None]) -> None:
        self._queue.put(callback)

    def dispatch_safe(self, callback: Callable[..., None], *args: Any, **kwargs: Any) -> None:
        def wrapped() -> None:
            callback(*args, **kwargs)

        self.dispatch(wrapped)

    def poll(self) -> None:
        while True:
            try:
                callback = self._queue.get_nowait()
            except queue.Empty:
                break
            callback()

    def schedule_polling(self, interval_ms: int = 100) -> None:
        def tick() -> None:
            self.poll()
            self._root.after(interval_ms, tick)

        self._root.after(interval_ms, tick)
