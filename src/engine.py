"""
SpamEngine: Runs all spammer sources in parallel using ThreadPoolExecutor.
Collects and prints a summary report after all threads complete.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
from loguru import logger
from src.base import BaseSpammer


class SpamEngine:
    def __init__(self, spammers: list[BaseSpammer], max_workers: int = 10):
        self.spammers = spammers
        self.max_workers = max_workers

    def run(self, phone: str, count: int) -> list[dict]:
        """Run all spammers concurrently. Returns list of result dicts."""
        results = []

        def _task(spammer: BaseSpammer) -> dict:
            import random, time
            # Stagger browser launches to avoid bandwidth contention
            time.sleep(random.uniform(0, 3))
            logger.info(f"[Engine] Starting {spammer.name} ({spammer.country})")
            return spammer.run(phone, count)

        with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
            futures = {pool.submit(_task, s): s for s in self.spammers}
            for future in as_completed(futures):
                spammer = futures[future]
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    logger.error(f"[Engine] {spammer.name} thread crashed: {e}")
                    results.append({"source": spammer.name, "success": 0, "fail": count})

        self._print_summary(results, phone)
        return results

    def _print_summary(self, results: list[dict], phone: str) -> None:
        total_success = sum(r["success"] for r in results)
        total_fail = sum(r["fail"] for r in results)
        total = total_success + total_fail

        print("\n" + "=" * 50)
        print(f"  📊 SPAM REPORT — {phone}")
        print("=" * 50)
        for r in results:
            icon = "✅" if r["success"] > 0 else "❌"
            print(f"  {icon} {r['source']:<15} success={r['success']}  fail={r['fail']}")
        print("-" * 50)
        print(f"  TOTAL: {total_success}/{total} sent successfully")
        print("=" * 50 + "\n")
        logger.info(f"[Engine] Done. Total success={total_success}/{total} for {phone}")
