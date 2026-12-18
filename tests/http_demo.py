"""End-to-end demo smoke test, launching a local HTTP server in this process."""
import argparse
import json
import os
import tempfile
import threading
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.error import HTTPError

temp=tempfile.TemporaryDirectory(prefix="route-a-http-")
os.environ["TUTOR_DATA_DIR"]=temp.name
from http.server import ThreadingHTTPServer
from app.web import Handler

def main(out):
    server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
    thread=threading.Thread(target=server.serve_forever,daemon=True)
    thread.start()
    base=f"http://127.0.0.1:{server.server_address[1]}"
    def get(path): return urlopen(base+path,timeout=30).read()
    def post(path,body):
        req=Request(base+path,data=json.dumps(body).encode(),headers={"Content-Type":"application/json"},method="POST")
        return json.loads(urlopen(req,timeout=30).read())
    try:
        assert b"Route A" in get("/")
        assert json.loads(get("/health"))["status"]=="ok"
        assert json.loads(get("/api/eval"))["versions"]["improved"]["accuracy"]==1
        assert get("/style.css") and get("/app.js")
        print("PASS: HTML, CSS/JS, health and evaluation served locally")
        s=post("/api/tasks",{"query":"請查詢 S1 滿分需要什麼，再計算 12+8，並匯出結果","version":"improved"})
        assert s["status"]=="awaiting_confirmation"
        assert s["steps"][0]["result"]["citations"][0]["id"]=="S1"
        assert s["steps"][1]["result"]["value"]==20
        try:
            get("/api/exports/"+s["id"])
            raise AssertionError("export should be blocked")
        except HTTPError as e: assert e.code==403
        print("PASS: MCP and calculator executed; export blocked before approval")
        assert json.loads(get("/api/tasks/"+s["id"]))["status"]=="awaiting_confirmation"
        d=post("/api/tasks/"+s["id"]+"/resume",{"decision":True})
        assert d["status"]=="completed"
        e=get("/api/exports/"+s["id"])
        assert "12+8 = 20" in e.decode()
        assert json.loads(get("/api/tasks/"+s["id"]))["status"]=="completed"
        print("PASS: explicit confirmation, state restored and export downloaded")
        if out:
            out.mkdir(parents=True,exist_ok=True)
            (out/"demo-awaiting.json").write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding="utf-8")
            (out/"demo-completed.json").write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding="utf-8")
            (out/"demo-report.txt").write_bytes(e)
    finally:
        server.shutdown()
        server.server_close()
        thread.join()

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path)
    main(p.parse_args().output)
