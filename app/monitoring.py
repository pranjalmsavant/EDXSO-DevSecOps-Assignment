import json,time,uuid
from datetime import datetime,timezone
from fastapi import Request,Response
from prometheus_client import Counter,Histogram,generate_latest,CONTENT_TYPE_LATEST
REQUESTS=Counter("studio_http_requests_total","HTTP requests",["method","route","status"])
LATENCY=Histogram("studio_http_request_duration_seconds","Request duration",["method","route"])

def install_monitoring(app):
    @app.middleware("http")
    async def trace(request: Request,call_next):
        request_id=str(uuid.uuid4())
        start=time.monotonic()
        status=500
        try:
            response=await call_next(request)
            status=response.status_code
            response.headers["X-Request-ID"]=request_id
            return response
        finally:
            elapsed=time.monotonic()-start
            route=getattr(request.scope.get("route"),"path","unmatched")
            if route not in ("/metrics","/health","/api/health"):
                REQUESTS.labels(request.method,route,str(status)).inc()
                LATENCY.labels(request.method,route).observe(elapsed)
                print(json.dumps({"timestamp":datetime.now(timezone.utc).isoformat(),"event":"http_request","request_id":request_id,"method":request.method,"route":route,"status":status,"duration_ms":round(elapsed*1000,2)}),flush=True)
    @app.get("/metrics",include_in_schema=False)
    def metrics():
        return Response(generate_latest(),media_type=CONTENT_TYPE_LATEST)
