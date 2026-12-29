"""Beginner-friendly ping monitor practicing Tier 1 Python skills.

Demonstrates: OOP, logging, custom exceptions, subprocess, and threading.
"""

import platform
import subprocess
import threading
from collections.abc import Callable
from dataclasses import dataclass

from net_qa.utils.exceptions import PingTimeoutError
from net_qa.utils.logging import get_logger

logger = get_logger(__name__)

PingRunner = Callable[[str, int, float], subprocess.CompletedProcess[str]]


def default_ping_runner(
    host: str,
    count: int,
    timeout_sec: float,
) -> subprocess.CompletedProcess[str]:
    """Run the system ``ping`` command using ``subprocess.run``."""
    count_flag = "-n" if platform.system() == "Windows" else "-c"
    cmd = ["ping", count_flag, str(count), host]
    try:
        return subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout_sec,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise PingTimeoutError(f"ping timed out for {host} after {timeout_sec}s") from exc


@dataclass(frozen=True)
class PingResult:
    """Result summary for a single ping check."""

    name: str
    host: str
    ok: bool
    returncode: int
    excerpt: str


class PingTarget:
    """Represents one device/host to check via ``ping``."""

    def __init__(self, name: str, host: str, count: int = 2, timeout_sec: float = 5.0) -> None:
        self.name = name
        self.host = host
        self.count = count
        self.timeout_sec = timeout_sec

    def check(self, runner: PingRunner = default_ping_runner) -> PingResult:
        """Execute one ping check and log a concise result."""
        logger.info("Checking %s (%s)...", self.name, self.host)
        proc = runner(self.host, self.count, self.timeout_sec)
        ok = proc.returncode == 0
        raw_excerpt = (proc.stdout or proc.stderr or "").strip()
        excerpt = raw_excerpt.splitlines()[-1] if raw_excerpt else ""
        if ok:
            logger.info("%s (%s) OK", self.name, self.host)
        else:
            logger.warning("%s (%s) FAILED (rc=%d)", self.name, self.host, proc.returncode)
        return PingResult(
            name=self.name,
            host=self.host,
            ok=ok,
            returncode=proc.returncode,
            excerpt=excerpt[:160],
        )


def check_targets_concurrently(
    targets: list[PingTarget],
    *,
    runner: PingRunner = default_ping_runner,
) -> list[PingResult]:
    """Run ``ping`` checks across multiple targets in parallel with ``threading``."""
    results: list[PingResult] = []
    lock = threading.Lock()

    def worker(target: PingTarget) -> None:
        try:
            res = target.check(runner=runner)
        except PingTimeoutError as exc:
            logger.error("%s (%s) timeout: %s", target.name, target.host, exc)
            res = PingResult(
                name=target.name,
                host=target.host,
                ok=False,
                returncode=-1,
                excerpt=str(exc),
            )
        with lock:
            results.append(res)

    threads = [threading.Thread(target=worker, args=(item,)) for item in targets]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    # Keep output deterministic regardless of thread finish order.
    order = {item.name: idx for idx, item in enumerate(targets)}
    results.sort(key=lambda r: order.get(r.name, 0))
    return results
