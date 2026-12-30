"""In-memory sliding-window anti-flood limiter."""

from __future__ import annotations

import time
from collections import defaultdict, deque


class AntiFloodService:
    def __init__(self, max_messages: int, window_seconds: float) -> None:
        if max_messages < 1:
            raise ValueError("max_messages must be >= 1")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be > 0")
        self._max_messages = max_messages
        self._window_seconds = window_seconds
        self._hits: dict[int, deque[float]] = defaultdict(deque)

    def allow(self, user_id: int, *, now: float | None = None) -> bool:
        moment = time.monotonic() if now is None else now
        bucket = self._hits[user_id]
        cutoff = moment - self._window_seconds
        while bucket and bucket[0] <= cutoff:
            bucket.popleft()
        if len(bucket) >= self._max_messages:
            return False
        bucket.append(moment)
        return True
