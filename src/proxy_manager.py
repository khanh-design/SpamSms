"""
Proxy manager: loads proxies.txt, rotates round-robin.
Falls back gracefully if file is empty or missing.
"""
from itertools import cycle
from pathlib import Path
from loguru import logger


class ProxyManager:
    def __init__(self, proxy_file: str = "proxies.txt"):
        self._pool = self._load(proxy_file)
        self._cycle = cycle(self._pool) if self._pool else None
        if self._pool:
            logger.info(f"[ProxyManager] Loaded {len(self._pool)} proxies")
        else:
            logger.info("[ProxyManager] No proxies loaded — running direct")

    def _load(self, path: str) -> list[str]:
        p = Path(path)
        if not p.exists():
            return []
        lines = [
            line.strip() for line in p.read_text().splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        return lines

    def get_proxy(self) -> str | None:
        """Return next proxy string or None if pool is empty."""
        if self._cycle is None:
            return None
        return next(self._cycle)

    @property
    def available(self) -> bool:
        return bool(self._pool)
