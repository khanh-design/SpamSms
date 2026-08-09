"""
Scheduler: schedule spam jobs at regular intervals using the 'schedule' library.
"""
import threading
import time
import schedule
from loguru import logger
from src.engine import SpamEngine


class SpamScheduler:
    def __init__(self, engine: SpamEngine, phone: str, count: int):
        self.engine = engine
        self.phone = phone
        self.count = count
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

    def _job(self):
        logger.info(f"[Scheduler] Triggered spam for {self.phone}")
        self.engine.run(self.phone, self.count)

    def start(self, interval_minutes: int):
        """Start scheduler in background thread."""
        schedule.every(interval_minutes).minutes.do(self._job)
        logger.info(f"[Scheduler] Running every {interval_minutes} min for {self.phone}")

        def _loop():
            while not self._stop_event.is_set():
                schedule.run_pending()
                time.sleep(1)

        self._thread = threading.Thread(target=_loop, daemon=True)
        self._thread.start()
        print(f"\n⏰ Scheduler started — every {interval_minutes} minutes")
        print("   Press CTRL+C to stop.\n")
        try:
            while not self._stop_event.is_set():
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()

    def stop(self):
        self._stop_event.set()
        schedule.clear()
        logger.info("[Scheduler] Stopped")
        print("\n[Scheduler] Stopped.")
