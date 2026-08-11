"""
SpamSms - Vietnamese + Indonesian OTP Spam Tool
Author: noobie | Refactored with multi-thread engine + scheduling
"""
import os
import sys
import json
import shutil
from pathlib import Path
from datetime import datetime
from loguru import logger

# ── Logging setup (T13) ──────────────────────────────────────────────────────
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)
log_file = LOG_DIR / f"spam_{datetime.now().strftime('%Y%m%d')}.log"

logger.remove()
logger.add(sys.stdout, format="<green>{time:HH:mm:ss}</green> | <level>{message}</level>", level="INFO")
logger.add(str(log_file), rotation="1 day", retention="7 days", level="DEBUG")

# ── Config ───────────────────────────────────────────────────────────────────
def load_config() -> dict:
    try:
        with open("config.json") as f:
            return json.load(f)
    except Exception:
        return {"max_per_source": 50, "delay_min": 1.0, "delay_max": 3.0, "use_proxy": False}

# ── Clear screen ─────────────────────────────────────────────────────────────
def clear():
    os.system("cls" if os.name == "nt" else "clear")
    try:
        shutil.rmtree("src/__pycache__", ignore_errors=True)
        shutil.rmtree("src/vn/__pycache__", ignore_errors=True)
        shutil.rmtree("src/id/__pycache__", ignore_errors=True)
    except Exception:
        pass

# ── Build spammer list ────────────────────────────────────────────────────────
def build_spammers(config: dict, proxy_mgr):
    from src.vn import (LongChauSpammer, BhxSpammer, PharmacitySpammer, TgddSpammer, DienmayxanhSpammer)

    klasses = [
        LongChauSpammer,
        BhxSpammer,
        PharmacitySpammer,
        TgddSpammer,
        DienmayxanhSpammer,
    ]
    return [cls(proxy_manager=proxy_mgr, config=config) for cls in klasses]

# ── Banner ───────────────────────────────────────────────────────────────────
BANNER = r"""
  ╔══════════════════════════════════════╗
  ║     S P A M   S M S   T O O L       ║
  ║         VN Edition  v2.0            ║
  ║           - noobie -                ║
  ╚══════════════════════════════════════╝

  Sources: LongChau · BachHoaXanh · Pharmacity · TGDD · DienmayXanh
"""

# ── Main ─────────────────────────────────────────────────────────────────────
def main():
    clear()
    print(BANNER)

    config = load_config()

    # Proxy setup
    from src.proxy_manager import ProxyManager
    proxy_mgr = ProxyManager("proxies.txt") if config.get("use_proxy") else None

    # Input
    phone = input("  [?] Số điện thoại mục tiêu: ").strip()
    if not phone:
        print("  [!] Cần nhập số điện thoại!")
        return

    try:
        count = int(input(f"  [?] Số lần gửi mỗi nguồn (max {config['max_per_source']}): ").strip())
    except ValueError:
        print("  [!] Số không hợp lệ!")
        return

    print("\n  Chế độ chạy:")
    print("  1. Chạy ngay một lần")
    print("  2. Lên lịch tự động (schedule)")
    mode = input("  [?] Chọn (1/2): ").strip()

    spammers = build_spammers(config, proxy_mgr)

    from src.engine import SpamEngine
    engine = SpamEngine(spammers)

    if mode == "2":
        try:
            interval = int(input("  [?] Lặp lại mỗi bao nhiêu phút? ").strip())
        except ValueError:
            interval = 10
        from src.scheduler import SpamScheduler
        scheduler = SpamScheduler(engine, phone, count)
        # Run once immediately, then schedule
        print(f"\n  🚀 Chạy ngay lần đầu cho {phone}...\n")
        engine.run(phone, count)
        scheduler.start(interval)
    else:
        print(f"\n  🚀 Đang spam {phone} — {count} lần/nguồn...\n")
        engine.run(phone, count)

    print(f"  📁 Log: {log_file}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n  [Exit] Dừng bởi người dùng.")
    except Exception as e:
        logger.exception(f"Fatal error: {e}")
