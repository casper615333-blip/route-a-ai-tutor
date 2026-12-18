"""Replay the same 10-question data with both rule versions over real MCP."""
import argparse
import asyncio
import json
from pathlib import Path
from .config import ROOT
from .workers import ResearchWorker

async def evaluate():
    cases=json.loads((ROOT/"knowledge/eval.json").read_text(encoding="utf-8"))
    versions={}
    for version in ("baseline","improved"):
        rows=[]
        worker=ResearchWorker()
        for q in cases:
            result=await worker.run(q["question"],version)
            predicted=result["citations"][0]["id"] if result["citations"] else None
            correct=(predicted==q["expected_id"] and q["expected_text"] in result["text"])
            rows.append({"id":q["id"],"question":q["question"],"expected_id":q["expected_id"],"expected_text":q["expected_text"],"predicted_id":predicted,"answer":result["text"],"citations":result["citations"],"top_candidate":result["candidates"][0] if result["candidates"] else None,"correct":correct})
        n=sum(r["correct"] for r in rows)
        versions[version]={"count":len(rows),"correct":n,"accuracy":n/len(rows),"rows":rows}
    return {"metric":"exact expected citation ID AND expected substring in answer","versions":versions}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    data=asyncio.run(evaluate())
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    for name,res in data["versions"].items():
        print(f"{name}: {res['correct']}/{res['count']} = {res['accuracy']:.0%}")
        for r in res["rows"]: print(f"  {r['id']} expected={r['expected_id']} actual={r['predicted_id'] or 'abstain'} {'PASS' if r['correct'] else 'FAIL'}")

if __name__=="__main__": main()
