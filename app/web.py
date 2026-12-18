"""Local-only HTTP interface for the demo; no remote accounts required."""
import asyncio
import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
from .agent import start,resume,load,TASK_ID
from .config import ROOT,RUNTIME
from threading import Lock

STATE_CHANGE=Lock()
STATIC=ROOT/"app/static"

class Handler(BaseHTTPRequestHandler):
    def reply(self,status,body,content_type="application/json; charset=utf-8",headers=None):
        if isinstance(body,dict): body=json.dumps(body,ensure_ascii=False).encode()
        if isinstance(body,str): body=body.encode()
        self.send_response(status)
        self.send_header("Content-Type",content_type)
        self.send_header("Content-Length",str(len(body)))
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Cache-Control","no-store")
        for k,v in (headers or {}).items(): self.send_header(k,v)
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        p=urlparse(self.path).path
        try:
            if p in ("/","/index.html"):
                return self.reply(200,(STATIC/"index.html").read_bytes(),"text/html; charset=utf-8")
            if p in ("/style.css","/app.js"):
                typ="text/css" if p.endswith("css") else "application/javascript"
                return self.reply(200,(STATIC/p[1:]).read_bytes(),typ+"; charset=utf-8")
            if p=="/health":
                return self.reply(200,{"status":"ok"})
            if p=="/api/eval":
                return self.reply(200,(ROOT/"docs/evidence/evaluation.json").read_bytes())
            m=re.fullmatch(r"/api/tasks/([a-f0-9]{32})",p)
            if m: return self.reply(200,load(m[1]))
            m=re.fullmatch(r"/api/exports/([a-f0-9]{32})",p)
            if m:
                state=load(m[1])
                authorized=any(x["tool"]=="export_report" and x.get("result",{}).get("filename")==m[1]+".txt" for x in state["steps"])
                if not authorized: return self.reply(403,{"error":"未獲得匯出權限"})
                return self.reply(200,(RUNTIME/"exports"/(m[1]+".txt")).read_bytes(),"text/plain; charset=utf-8",{"Content-Disposition":'attachment; filename="rubric-report.txt"'})
            return self.reply(404,{"error":"找不到資源"})
        except FileNotFoundError: return self.reply(404,{"error":"找不到任務或檔案"})
        except Exception: return self.reply(500,{"error":"本機服務發生錯誤"})
    def do_POST(self):
        # Reject cross-origin browser requests. Local demo assumes a trusted local user.
        if self.headers.get("Origin"):
            origin=urlparse(self.headers["Origin"])
            if origin.netloc!=self.headers.get("Host"): return self.reply(403,{"error":"不允許跨站請求"})
        if not self.headers.get("Content-Type","").startswith("application/json"):
            return self.reply(415,{"error":"必須使用 JSON"})
        try:
            n=int(self.headers.get("Content-Length","0"))
            if n<1 or n>16384: return self.reply(413,{"error":"請求長度不合法"})
            body=json.loads(self.rfile.read(n))
            if not isinstance(body,dict): raise ValueError("無效的請求")
            path=urlparse(self.path).path
            with STATE_CHANGE:
                if path=="/api/tasks":
                    if not isinstance(body.get("query"),str): raise ValueError("需要文字問題")
                    state=asyncio.run(start(body["query"],body.get("version","improved")))
                else:
                    m=re.fullmatch(r"/api/tasks/([a-f0-9]{32})/resume",path)
                    if not m: return self.reply(404,{"error":"找不到資源"})
                    decision=body.get("decision")
                    if decision is not None and type(decision) is not bool: raise ValueError("確認必須是布林值")
                    state=asyncio.run(resume(m[1], decision))
            return self.reply(200,state)
        except (ValueError,TypeError) as e: return self.reply(400,{"error":str(e)})
        except FileNotFoundError: return self.reply(404,{"error":"找不到任務"})
        except Exception: return self.reply(500,{"error":"任務執行失敗"})
if __name__=="__main__":
    host=os.environ.get("HOST","127.0.0.1")
    port=int(os.environ.get("PORT","8080"))
    print(f"Route A AI Tutor listening at http://{host}:{port}",flush=True)
    ThreadingHTTPServer((host,port),Handler).serve_forever()
