import time
from app.db import connect
from app.worker import celery,MAX_ATTEMPTS,log

def dispatch():
    with connect() as db:
        stale=db.execute("SELECT * FROM jobs WHERE status='running' AND lease_until < now() FOR UPDATE SKIP LOCKED").fetchall()
        for job in stale:
            status="queued"
            if job["attempts"]>=MAX_ATTEMPTS:
                db.execute("UPDATE users SET reserved=reserved-1 WHERE id=%s",(job["user_id"],))
                status="failed"
            db.execute("UPDATE jobs SET status=%s,run_token=NULL,lease_until=NULL,next_dispatch_at=now(),updated_at=now() WHERE id=%s",(status,job["id"]))
            log("stale_job_reconciled",job_id=job["id"],status=status)
        jobs=db.execute("SELECT id FROM jobs WHERE status='queued' AND next_dispatch_at <= now() ORDER BY created_at LIMIT 100 FOR UPDATE SKIP LOCKED").fetchall()
        for job in jobs:
            db.execute("UPDATE jobs SET next_dispatch_at=now()+interval '5 minutes' WHERE id=%s",(job["id"],))
    for job in jobs:
        try:
            celery.send_task("studio.generate",args=[str(job["id"])],retry=False)
        except Exception as exc:
            log("queue_publish_failed",job_id=job["id"],error_type=type(exc).__name__)
            with connect() as db:
                db.execute("UPDATE jobs SET next_dispatch_at=now()+interval '5 seconds' WHERE id=%s AND status='queued'",(job["id"],))

if __name__=="__main__":
    while True:
        try:
            dispatch()
        except Exception as exc:
            log("dispatch_error",error_type=type(exc).__name__)
        time.sleep(2)
