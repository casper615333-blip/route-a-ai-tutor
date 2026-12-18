"""Two skill-driven workers. The orchestrator invokes them as tools."""
from .config import ROOT
from .calculator import calculate
from .mcp_client import retrieve

class ResearchWorker:
    skill_path=ROOT/"skills/research/SKILL.md"
    async def run(self, query, version):
        skill=self.skill_path.read_text(encoding="utf-8")
        if "只使用本機" not in skill: raise RuntimeError("Research skill policy missing")
        candidates=await retrieve(query,version)
        if not candidates or candidates[0]["score"]<0.11:
            return {"text":"知識庫沒有足夠相關的依據，無法確認答案。","citations":[],"candidates":candidates}
        hit=candidates[0]
        return {"text":hit["text"],"citations":[{"id":hit["id"],"source":hit["source"],"score":hit["score"]}],"candidates":candidates}

class CalculationWorker:
    skill_path=ROOT/"skills/calculation/SKILL.md"
    async def run(self,expression):
        skill=self.skill_path.read_text(encoding="utf-8")
        if "AST 白名單" not in skill: raise RuntimeError("Calculation skill policy missing")
        value=calculate(expression)
        return {"text":f"{expression} = {value:g}","expression":expression,"value":value,"citations":[]}
