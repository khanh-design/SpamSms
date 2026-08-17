"""
GUI Engine — bridges GUI ↔ SpamSms backend.
Runs spam in background threads and sends progress via callbacks.
"""
import threading
from typing import Callable
from loguru import logger


class GuiEngine:
    """Wraps the spam engine for GUI use with progress callbacks."""

    def __init__(self):
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

    # ── Public API ────────────────────────────────────────────────────────────

    def start(
        self,
        phone: str,
        count: int,
        sources: list[str],
        on_log: Callable[[str], None],
        on_result: Callable[[str, bool], None],
        on_done: Callable[[int, int], None],
        schedule_interval: int = 0,
    ):
        """Start spam in background thread."""
        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._run,
            args=(phone, count, sources, on_log, on_result, on_done, schedule_interval),
            daemon=True,
        )
        self._thread.start()

    def stop(self):
        """Signal the background thread to stop."""
        self._stop_event.set()

    def is_running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    # ── Internal ──────────────────────────────────────────────────────────────

    # Playwright spammer names (browser-based, run sequentially)
    _PLAYWRIGHT_SOURCES = {"BachHoaXanh", "TGDD", "DienmayXanh", "Pharmacity"}

    def _run(self, phone, count, sources, on_log, on_result, on_done, schedule_interval):
        import time

        try:
            config = self._load_config()
            spammers = self._build_spammers(sources, config, None)

            # Split into fast (HTTP) and slow (Playwright) groups
            http_spammers = [sp for sp in spammers if sp.name not in self._PLAYWRIGHT_SOURCES]
            pw_spammers   = [sp for sp in spammers if sp.name in self._PLAYWRIGHT_SOURCES]

            rounds = 0
            while not self._stop_event.is_set():
                rounds += 1
                if schedule_interval > 0 and rounds > 1:
                    on_log(f"⏰ Đợi {schedule_interval} phút...")
                    for _ in range(schedule_interval * 60):
                        if self._stop_event.is_set():
                            break
                        time.sleep(1)
                    if self._stop_event.is_set():
                        break

                success = fail = 0
                lock = threading.Lock()

                def _send_one(sp):
                    nonlocal success, fail
                    ok = False
                    try:
                        on_log(f"🔄 Đang gửi {sp.name}...")
                        for _ in range(max(1, count)):
                            if self._stop_event.is_set():
                                break
                            ok = sp.send(phone)
                    except Exception as e:
                        logger.warning(f"[{sp.name}] send error: {e}")
                        on_log(f"⚠️ {sp.name} lỗi: {str(e)[:60]}")
                        ok = False
                    icon = "✅" if ok else "❌"
                    on_log(f"{icon} {sp.name} → {'thành công' if ok else 'thất bại'}")
                    on_result(sp.name, ok)
                    with lock:
                        if ok:
                            success += 1
                        else:
                            fail += 1

                # ── HTTP sources: parallel (lightweight) ─────────
                if http_spammers:
                    on_log(f"⚡ Gửi {len(http_spammers)} nguồn HTTP song song...")
                    threads = [
                        threading.Thread(target=_send_one, args=(sp,), daemon=True)
                        for sp in http_spammers
                    ]
                    for t in threads:
                        t.start()
                    for t in threads:
                        t.join()

                # ── Fix Windows asyncio event loop for Playwright subprocess ──
                import asyncio, os
                if hasattr(asyncio, "WindowsSelectorEventLoopPolicy"):
                    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
                # Ensure Playwright finds its browsers
                lappdata = os.environ.get("LOCALAPPDATA", "")
                if lappdata:
                    os.environ.setdefault(
                        "PLAYWRIGHT_BROWSERS_PATH",
                        os.path.join(lappdata, "ms-playwright"),
                    )

                if pw_spammers:
                    on_log(f"🌐 Gửi {len(pw_spammers)} nguồn Playwright tuần tự...")
                    for sp in pw_spammers:
                        if self._stop_event.is_set():
                            break
                        _send_one(sp)

                on_done(success, fail)
                if schedule_interval == 0:
                    break

        except Exception as e:
            logger.error(f"GuiEngine error: {e}")
            on_log(f"❌ Lỗi engine: {e}")
            on_done(0, 0)



    def _load_config(self) -> dict:
        import json, os
        cfg_path = os.path.join(os.path.dirname(__file__), "config.json")
        try:
            with open(cfg_path) as f:
                return json.load(f)
        except Exception:
            return {"max_per_source": 10, "delay_min": 1, "delay_max": 3}

    def _build_spammers(self, source_names: list[str], config: dict, proxy_mgr):
        from src.vn import (
            LongChauSpammer, BhxSpammer, PharmacitySpammer,
            TgddSpammer, DienmayxanhSpammer,
            ViettelPostSpammer, Tv360Spammer, FptShopSpammer,
        )
        all_map = {
            "LongChau":    LongChauSpammer,
            "BachHoaXanh": BhxSpammer,
            "Pharmacity":  PharmacitySpammer,
            "TGDD":        TgddSpammer,
            "DienmayXanh": DienmayxanhSpammer,
            "ViettelPost": ViettelPostSpammer,
            "TV360":       Tv360Spammer,
            "FPTShop":     FptShopSpammer,
        }
        return [
            cls(proxy_manager=proxy_mgr, config=config)
            for name, cls in all_map.items()
            if name in source_names
        ]
