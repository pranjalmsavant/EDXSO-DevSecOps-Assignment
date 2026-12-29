import os
from contextlib import contextmanager
import psycopg
from psycopg.rows import dict_row

@contextmanager
def connect(uid=None):
    with psycopg.connect(host=os.getenv("DB_HOST","db"), dbname="studio",
                         user=os.environ["DB_USER"],password=os.environ["DB_PASSWORD"],
                         row_factory=dict_row,connect_timeout=5) as db:
        if uid is not None:
            db.execute("SELECT set_config('app.user_id',%s,true)",(uid,))
        yield db
