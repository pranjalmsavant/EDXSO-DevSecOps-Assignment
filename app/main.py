import hmac
import html
import os
from pathlib import Path
from uuid import UUID,uuid4
from fastapi import Depends,FastAPI,Header,HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel,Field
from app.db import connect
from app.monitoring import install_monitoring

app = FastAPI(title="EDXSO demo studio",docs_url=None,redoc_url=None,openapi_url=None)
install_monitoring(app)

@app.get("/",response_class=HTMLResponse)
def home():
    page = Path(__file__).with_name("web.html").read_text(encoding="utf-8")
    return page.replace("__API_BASE__",html.escape(os.getenv("FRONTEND_API_BASE","/api"),quote=True))

@app.get("/health")
@app.get("/api/health")
def health():
    with connect() as db:
        db.execute("SELECT 1")
    return {"status":"ok"}

def user(authorization: str = Header(default="")):
    if not authorization.startswith("Bearer "):
        raise HTTPException(401,"Bearer token required")
    token=authorization[7:]
    for uid,var in (("demo-a","DEMO_TOKEN_A"),("demo-b","DEMO_TOKEN_B")):
        expected=os.environ.get(var,"")
        if expected and hmac.compare_digest(token,expected):
            return uid
    raise HTTPException(401,"Invalid token")

class Generate(BaseModel):
    title: str = Field(min_length=1,max_length=120)
    simulate_failure: bool = False

@app.get("/api/credits")
def credits(uid: str=Depends(user)):
    with connect(uid) as db:
        data=db.execute("SELECT credits,reserved FROM users WHERE id=%s",(uid,)).fetchone()
    return {**data,"available":data["credits"]-data["reserved"]}

@app.post("/api/generate",status_code=202)
def create_job(body: Generate,uid: str=Depends(user),idempotency_key: str=Header(min_length=1,max_length=128)):
    with connect(uid) as db:
        account=db.execute("SELECT * FROM users WHERE id=%s FOR UPDATE",(uid,)).fetchone()
        existing=db.execute("SELECT * FROM jobs WHERE user_id=%s AND idem_key=%s",(uid,idempotency_key)).fetchone()
        if existing:
            if existing["title"]!=body.title or existing["simulate_failure"]!=body.simulate_failure:
                raise HTTPException(409,"Idempotency key reused with different input")
            return {"job_id":existing["id"],"status":existing["status"]}
        if account["credits"]-account["reserved"]<1:
            raise HTTPException(402,"Insufficient available credits")
        job_id=uuid4()
        db.execute("UPDATE users SET reserved=reserved+1 WHERE id=%s",(uid,))
        db.execute("INSERT INTO jobs(id,user_id,idem_key,title,simulate_failure) VALUES (%s,%s,%s,%s,%s)",(job_id,uid,idempotency_key,body.title,body.simulate_failure))
    from app.worker import log
    log("job_created",job_id=job_id,user_id=uid)
    return {"job_id":job_id,"status":"queued"}

@app.get("/api/jobs/{job_id}")
def job_status(job_id: UUID,uid: str=Depends(user)):
    with connect(uid) as db:
        result=db.execute("SELECT id,status,attempts,created_at,updated_at FROM jobs WHERE id=%s AND user_id=%s",(job_id,uid)).fetchone()
    if not result:
        raise HTTPException(404,"Job not found")
    return result
