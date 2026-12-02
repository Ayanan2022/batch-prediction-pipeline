"""Python scheduler: runs the batch prediction job every N minutes.

Usage:
    python scheduler.py              # every SCHEDULE_INTERVAL_MINUTES (5)
    python scheduler.py --interval 10
"""
import argparse
import logging
import time

from batch_predict import run_batch
from config import SCHEDULE_INTERVAL_MINUTES

log = logging.getLogger("scheduler")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--interval", type=float, default=SCHEDULE_INTERVAL_MINUTES,
                        help="interval between runs, in minutes")
    args = parser.parse_args()
    interval_sec = args.interval * 60

    log.info("Scheduler started: running batch job every %s minutes", args.interval)
    while True:
        started = time.monotonic()
        try:
            run_batch()
        except Exception:
            log.error("Run failed, will retry on next schedule")
        elapsed = time.monotonic() - started
        time.sleep(max(0.0, interval_sec - elapsed))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log.info("Scheduler stopped")
