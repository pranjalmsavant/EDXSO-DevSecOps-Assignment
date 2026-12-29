import json
import os
import time
from uuid import uuid4
from celery import Celery
from app.db import connect

celery = Celery("studio", broker=os.environ["REDIS_URL"])
celery.conf.update(task_acks_late=True, task_reject_on_worker_lost=True,
                   worker_prefetch_multiplier=1, task_ignore_result=True,
                   broker_transport_options={"visibility_timeout": 180})
MAX_ATTEMPTS = 3

def log(event, **fields):
    print(json.dumps({"event": event, **fields}, default=str), flush=True)

@celery.task(name="studio.generate")
def generate(job_id):
    token = uuid4()
    with connect() as db:
        job = db.execute("SELECT * FROM jobs WHERE id=%s FOR UPDATE", (job_id,)).fetchone()
        if not job or job["status"] != "queued":
            return
        db.execute("""UPDATE jobs SET status='running', attempts=attempts+1,
            run_token=%s, lease_until=now()+interval '120 seconds', updated_at=now()
            WHERE id=%s""", (token, job_id))
    log("job_started", job_id=job_id)
    try:
        time.sleep(max(30, min(90, int(os.getenv("GENERATION_SECONDS", "30")))))
        if job["simulate_failure"]:
            raise RuntimeError("Synthetic failure")
        with connect() as db:
            current = db.execute("SELECT * FROM jobs WHERE id=%s FOR UPDATE", (job_id,)).fetchone()
            if current["status"] != "running" or current["run_token"] != token:
                return
            db.execute("INSERT INTO credit_ledger(job_id,user_id,amount) VALUES (%s,%s,1)",
                       (job_id,current["user_id"]))
            db.execute("UPDATE users SET credits=credits-1,reserved=reserved-1 WHERE id=%s",
                       (current["user_id"],))
            db.execute("""UPDATE jobs SET status='succeeded', run_token=NULL,
                lease_until=NULL, updated_at=now() WHERE id=%s""", (job_id,))
        log("job_succeeded", job_id=job_id)
    except Exception as exc:
        log("job_attempt_failed", job_id=job_id, error_type=type(exc).__name__)
        with connect() as db:
            current = db.execute("SELECT * FROM jobs WHERE id=%s FOR UPDATE", (job_id,)).fetchone()
            if current["status"] != "running" or current["run_token"] != token:
                return
            if current["attempts"] >= MAX_ATTEMPTS:
                db.execute("UPDATE users SET reserved=reserved-1 WHERE id=%s", (current["user_id"],))
                status = "failed"
            else:
                status = "queued"
            db.execute("""UPDATE jobs SET status=%s, run_token=NULL, lease_until=NULL,
                next_dispatch_at=now()+interval '3 seconds', updated_at=now() WHERE id=%s""",
                (status, job_id))
