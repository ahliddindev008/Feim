from collections import OrderedDict, deque
from time import monotonic
from typing import Callable
from urllib.parse import urlsplit


def normalize_origin(value: str, *, origin_header: bool = False) -> str | None:
    if not value or value == "null":
        return None
    try:
        parsed = urlsplit(value)
        if (
            parsed.scheme.lower() not in {"http", "https"}
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or (origin_header and (parsed.path or parsed.query or parsed.fragment))
        ):
            return None
        port = parsed.port
    except ValueError:
        return None

    scheme = parsed.scheme.lower()
    hostname = parsed.hostname.lower()
    if ":" in hostname:
        hostname = f"[{hostname}]"
    if port is not None and not (
        (scheme == "http" and port == 80)
        or (scheme == "https" and port == 443)
    ):
        hostname = f"{hostname}:{port}"
    return f"{scheme}://{hostname}"


class LoginAttemptLimiter:
    def __init__(
        self,
        max_attempts: int,
        window_seconds: int,
        max_clients: int = 10_000,
        clock: Callable[[], float] = monotonic,
    ):
        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self.max_clients = max_clients
        self._clock = clock
        self._attempts: OrderedDict[str, deque[float]] = OrderedDict()

    def _recent_attempts(self, client_ip: str, now: float) -> deque[float]:
        attempts = self._attempts.get(client_ip, deque())
        cutoff = now - self.window_seconds
        while attempts and attempts[0] <= cutoff:
            attempts.popleft()
        if attempts:
            self._attempts.move_to_end(client_ip)
        else:
            self._attempts.pop(client_ip, None)
        return attempts

    def allowed(self, client_ip: str) -> bool:
        return len(self._recent_attempts(client_ip, self._clock())) < self.max_attempts

    def record(self, client_ip: str) -> None:
        now = self._clock()
        attempts = self._recent_attempts(client_ip, now)
        if not attempts:
            if len(self._attempts) >= self.max_clients:
                self._attempts.popitem(last=False)
            attempts = deque()
            self._attempts[client_ip] = attempts
        attempts.append(now)
        self._attempts.move_to_end(client_ip)

    def reset(self, client_ip: str) -> None:
        self._attempts.pop(client_ip, None)
