import json,time,urllib.request
from html.parser import HTMLParser
from prometheus_client import Gauge,start_http_server
OK=Gauge("studio_frontend_contract_ok","Frontend API contract and health")
class Config(HTMLParser):
    base=None
    def handle_starttag(self,tag,attrs):
        if tag=="meta":
            data=dict(attrs)
            if data.get("name")=="studio-api-base":
                self.base=data.get("content")
def check():
    with urllib.request.urlopen("http://edge:8080/",timeout=4) as r:
        p=Config()
        p.feed(r.read().decode())
    if p.base!="/api":
        raise ValueError("Unexpected frontend API base")
    with urllib.request.urlopen("http://edge:8080/api/health",timeout=4) as r:
        if json.load(r).get("status")!="ok":
            raise ValueError("Health failed")
if __name__=="__main__":
    start_http_server(9100)
    while True:
        try:
            check()
            OK.set(1)
        except Exception as exc:
            OK.set(0)
            print(json.dumps({"event":"frontend_probe_failed","error":type(exc).__name__}),flush=True)
        time.sleep(10)
