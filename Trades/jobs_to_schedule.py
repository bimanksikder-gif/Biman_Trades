"""Schedule the recurring PostgreSQL data update jobs with django-apscheduler."""

from __future__ import annotations

import logging
import os
import subprocess
import sys
from pathlib import Path

import django
from apscheduler.events import EVENT_JOB_ERROR, EVENT_JOB_EXECUTED
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from django.conf import settings
from django_apscheduler.jobstores import DjangoJobStore
from django_apscheduler.util import close_old_connections

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Biman_Trades.settings")
django.setup()

LOGGER = logging.getLogger(__name__)
SCRIPT_ROOT = Path(__file__).resolve().parent / "DB_Update_py"

JOB_SCHEDULES = {
    "btst-postgres": ("BTST_Postgres.py", {"hour": 15, "minute": 20}),
    "bulk-block-orders": ("Bulk_Block_Order_Postgres.py", {"hour": 16, "minute": 5}),
    "gainers-losers-morning": ("Gainers_Loosers_Daily_Postgres.py", {"hour": 9, "minute": 8}),
    "gainers-losers-evening": ("Gainers_Loosers_Daily_Postgres.py", {"hour": 16, "minute": 0}),
    "indicators-postgres": ("Indicators_Postgres.py", {"hour": 16, "minute": 20}),
    "intraday-open-high-low": ("Intraday_Open_H_L.py", {"hour": 9, "minute": 8}),
    "short-sell-orders": ("Short_Sell_Orders_NSE_Postgres.py", {"hour": 16, "minute": 10}),
}


def run_script(script_name: str) -> None:
    """Run one data-update script in its own Python process."""
    script_path = SCRIPT_ROOT / script_name
    if not script_path.is_file():
        raise FileNotFoundError(f"Scheduled script was not found: {script_path}")

    LOGGER.info("Starting scheduled job: %s", script_name)
    completed = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=SCRIPT_ROOT,
        check=False,
        capture_output=True,
        text=True,
        errors="replace",
        env=os.environ.copy(),
    )
    if completed.stdout:
        LOGGER.info("%s output:\n%s", script_name, completed.stdout.rstrip())
    if completed.stderr:
        LOGGER.warning("%s errors:\n%s", script_name, completed.stderr.rstrip())
    if completed.returncode:
        raise RuntimeError(f"{script_name} exited with status {completed.returncode}")

    LOGGER.info("Finished scheduled job: %s", script_name)


@close_old_connections
def scheduled_job(script_name: str) -> None:
    run_script(script_name)


def log_job_event(event) -> None:
    if event.exception:
        LOGGER.error("Scheduled job %s failed", event.job_id, exc_info=event.exception)
    else:
        LOGGER.info("Scheduled job %s completed", event.job_id)


def build_scheduler() -> BlockingScheduler:
    scheduler = BlockingScheduler(timezone=settings.TIME_ZONE)
    scheduler.add_jobstore(DjangoJobStore(), "default")
    scheduler.add_listener(log_job_event, EVENT_JOB_EXECUTED | EVENT_JOB_ERROR)

    for job_id, (script_name, schedule) in JOB_SCHEDULES.items():
        scheduler.add_job(
            scheduled_job,
            trigger=CronTrigger(**schedule, timezone=settings.TIME_ZONE),
            args=[script_name],
            id=job_id,
            name=script_name,
            replace_existing=True,
            max_instances=1,
            coalesce=True,
            misfire_grace_time=3600,
        )

    return scheduler


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    scheduler = build_scheduler()
    LOGGER.info("Starting scheduler for %d jobs", len(JOB_SCHEDULES))
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        LOGGER.info("Stopping scheduler")
        scheduler.shutdown(wait=False)


if __name__ == "__main__":
    main()
