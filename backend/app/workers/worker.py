"""Background worker that polls for pending removal jobs and executes them."""
import logging
import time

from app.core.database import SessionLocal
from app.services import job_service

log = logging.getLogger("dqworker")


def run_worker_loop(poll_interval: int = 10, max_jobs_per_poll: int = 5):
    """Blocking loop: pick up pending jobs and execute them."""
    log.info("Worker started (poll=%ds, batch=%d)", poll_interval, max_jobs_per_poll)
    while True:
        db = SessionLocal()
        try:
            jobs = job_service.pending_jobs(db, limit=max_jobs_per_poll)
            for job in jobs:
                log.info("Executing job %s for broker %s", job.id, job.broker_id)
                job_service.execute_job(db, job)
                log.info("Job %s finished with status %s", job.id, job.status.value)
        except Exception as exc:
            log.exception("Worker error: %s", exc)
        finally:
            db.close()
        time.sleep(poll_interval)