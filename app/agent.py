"""Bounded, rule-driven planning, worker orchestration, confirmation and resume."""
import json
import re
import uuid
import threading
from datetime import datetime, timezone
from pathlib import Path
from .config import RUNTIME
from .workers import ResearchWorker, CalculationWorker

MAX_STEPS=4
TASK_ID=re.compile(r"^[a-f0-9]{32}$")
MATH=re.compile(r"(?<!\w)[(]?\d+(?:\.\d+)?(?:\s*[+\-*/×÷＋－]\s*[(]?\d+(?:\.\d+)?[)]?)+")
LOCK=threading.RLock()

def utc():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def paths():
    for sub in ("tasks","exports"):
        (RUNTIME/sub).mkdir(parents=True,exist_ok=True)

def state_path(task_id):
    if not TASK_ID.fullmatch(task_id): raise ValueError("無效的任務 ID")
    paths()
    return RUNTIME/"tasks"/f"{task_id}.json"

def save(state):
    path=state_path(state["id"])
    tmp=path.with_suffix(".tmp")
    with LOCK:
        tmp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding="utf-8")
        tmp.replace(path)

def load(task_id):
    with LOCK: return json.loads(state_path(task_id).read_text(encoding="utf-8"))

def plan(query):
    steps=[]
    math=MATH.search(query)
    wants_export=bool(re.search(r"匯出|存成檔案|export",query,re.I))
    research=query
    if math:
        # Remove arithmetic and export instructions before search.
        research=re.split(r"再(?:幫我)?計算|[，,；;]\s*計算|\bcalculate\b|計算",query,flags=re.I)[0]
        if research==query: research=query[:math.start()]
    research=re.split(r"[，,；;]\s*(?:並|再)?(?:匯出|存成檔案)|(?:並|再)匯出",research)[0].strip(" ，。？?；;!！")
    is_math_only=bool(math) and (not research or research in {"請","幫我","請幫我","算","幫我算","請算"})
    if not is_math_only and research and not re.fullmatch(r"(?:請|幫我|請幫我)?(?:匯出|export)",research,re.I):
        steps.append({"tool":"search_rubric","argument":research,"worker":"Research Worker","skill":"skills/research/SKILL.md"})
    if math: steps.append({"tool":"calculate","argument":math.group().strip(),"worker":"Calculation Worker","skill":"skills/calculation/SKILL.md"})
    if wants_export: steps.append({"tool":"export_report","argument":"task report","worker":"Orchestrator","skill":"confirmation policy"})
    if not steps: steps.append({"tool":"search_rubric","argument":query,"worker":"Research Worker","skill":"skills/research/SKILL.md"})
    return steps[:MAX_STEPS]

def audit(state,event,**fields):
    state["events"].append({"time":utc(),"event":event,**fields})

def summary(state):
    lines=[x["result"]["text"] for x in state["steps"] if x.get("result") and x["tool"]!="export_report"]
    for item in state["steps"]:
        for c in item.get("result",{}).get("citations",[]): lines.append(f"[{c['id']}] {c['source']}（相似度 {c['score']:.3f}）")
    return "\n".join(lines) or "目前沒有可用的結果。"

async def run(state, *, decision=None):
    state["status"]="running"
    save(state)
    while state["index"]<len(state["steps"]) and state["index"]<MAX_STEPS:
        step=state["steps"][state["index"]]
        tool=step["tool"]
        if tool=="export_report" and decision is not True:
            if decision is False:
                step["result"]={"text":"使用者拒絕匯出，未建立檔案。","citations":[]}
                audit(state,"denied",tool=tool)
                state["index"]+=1
                save(state)
                continue
            state["status"]="awaiting_confirmation"
            audit(state,"confirmation_requested",tool=tool)
            save(state)
            return state
        audit(state,"tool_started",tool=tool,step=state["index"]+1)
        try:
            if tool=="search_rubric":
                result=await ResearchWorker().run(step["argument"],state["version"])
            elif tool=="calculate":
                result=await CalculationWorker().run(step["argument"])
            elif tool=="export_report":
                paths()
                audit(state,"confirmed",tool=tool)
                filename=f"{state['id']}.txt"
                dest=RUNTIME/"exports"/filename
                dest.write_text(summary(state),encoding="utf-8")
                result={"text":"已經由人工確認匯出結果。","filename":filename,"citations":[]}
            else: raise ValueError("未授權工具")
        except Exception as exc:
            result={"text":f"工具執行失敗（{type(exc).__name__}），請調整問題後重試。","citations":[]}
            audit(state,"tool_failed",tool=tool,error_type=type(exc).__name__)
        step["result"]=result
        state["index"]+=1
        audit(state,"tool_finished",tool=tool)
        decision=None
        save(state)
    state["status"]="completed"
    state["answer"]=summary(state)
    audit(state,"completed",steps=state["index"])
    save(state)
    return state

async def start(query,version="improved"):
    query=query.strip()
    if not query or len(query)>1000: raise ValueError("問題長度須為 1–1000 字")
    if version not in {"baseline","improved"}: raise ValueError("無效的版本")
    state={"id":uuid.uuid4().hex,"query":query,"version":version,"status":"created","index":0,"max_steps":MAX_STEPS,"steps":plan(query),"events":[]}
    audit(state,"created")
    return await run(state)

async def resume(task_id,decision=None):
    state=load(task_id)
    if state["status"]=="completed": return state
    if state["status"]=="awaiting_confirmation" and type(decision) is not bool: return state
    # A started-but-unfinished read/calculation is idempotent. Export filenames are fixed per task.
    return await run(state,decision=decision if state["status"]=="awaiting_confirmation" else None)
