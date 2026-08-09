"""
Base class for all SMS spammer modules.
Each source inherits this and implements send().
"""
import time
import random
from abc import ABC, abstractmethod
from loguru import logger


class BaseSpammer(ABC):
    """Abstract base for all spam sources."""

    name: str = "Unknown"
    country: str = "??"

    def __init__(self, proxy_manager=None, config: dict = None):
        self.proxy = proxy_manager
        self.config = config or {}
        self.max_count = self.config.get("max_per_source", 50)
        self.delay_min = self.config.get("delay_min", 1.0)
        self.delay_max = self.config.get("delay_max", 3.0)

    @abstractmethod
    def send(self, phone: str) -> bool:
        """Send one OTP/SMS to phone. Return True on success."""
        ...

    def run(self, phone: str, count: int) -> dict:
        """Run spam loop up to count (capped at max_count)."""
        limit = min(count, self.max_count)
        success = 0
        fail = 0

        for i in range(limit):
            try:
                ok = self.send(phone)
                if ok:
                    success += 1
                    logger.success(f"[{self.name}] #{i+1} ✅ {phone}")
                else:
                    fail += 1
                    logger.warning(f"[{self.name}] #{i+1} ❌ {phone}")
            except Exception as e:
                fail += 1
                logger.error(f"[{self.name}] #{i+1} ERROR: {e}")

            if i < limit - 1:
                delay = random.uniform(self.delay_min, self.delay_max)
                time.sleep(delay)

        return {"source": self.name, "success": success, "fail": fail}

    def get_proxy_url(self) -> str | None:
        """Return proxy URL string for httpx 0.28+, or None."""
        if self.proxy:
            return self.proxy.get_proxy()
        return None
