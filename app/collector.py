import os,time
from prometheus_client import Gauge,start_http_server
from redis import Redis
from app.db import connect
from app.worker import celery
JOBS=Gauge("studio_jobs","Persisted jobs by status",["status"])
QUEUE=Gauge("studio_redis_queue_length","Ready messages in Redis")
WORKER=Gauge("studio_worker_up","At least one worker responds")
DB_UP=Gauge("studio_db_up","Database metrics collection succeeds")
REDIS_UP=Gauge("studio_redis_up","Redis metrics collection succeeds")
def refresh():
    try:
        with connect() as db:
            rows=db.execute("SELECT status,n FROM job_status_counts").fetchall()
        counts={r["status"]:r["n"] for r in rows}
        for status in ("queued","running","succeeded","failed"):
            JOBS.labels(status).set(counts.get(status,0))
        DB_UP.set(1)
    except Exception:
        DB_UP.set(0)
    try:
        QUEUE.set(Redis.from_url(os.environ["REDIS_URL"],socket_connect_timeout=2,socket_timeout=2).llen("celery"))
        REDIS_UP.set(1)
    except Exception:
        REDIS_UP.set(0)
    try:
        WORKER.set(int(bool(celery.control.ping(timeout=1))))
    except Exception:
        WORKER.set(0)
if __name__=="__main__":
    start_http_server(9101)
    while True:
        refresh()
        time.sleep(10)
