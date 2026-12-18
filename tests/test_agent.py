import asyncio
import json
import os
import tempfile
import unittest
from pathlib import Path

_tmp=tempfile.TemporaryDirectory()
os.environ["TUTOR_DATA_DIR"]=_tmp.name

from app.agent import start,resume,load,MAX_STEPS,state_path
from app.calculator import calculate
from app.vector_store import VectorStore
from app.mcp_client import retrieve
from app.config import RUNTIME

class ToolTests(unittest.TestCase):
    def test_safe_calculator(self):
        self.assertEqual(calculate("(12+8)*2"),40)
        self.assertEqual(calculate("2×3+4"),10)
        with self.assertRaises(ValueError): calculate("__import__('os')")
        with self.assertRaises(ValueError): calculate("2**999")
        with self.assertRaises(ZeroDivisionError): calculate("1/0")
    def test_vector_database(self):
        index=VectorStore()
        self.assertEqual(index.search("S2 RAG 評估集")[0]["id"],"S2")
        self.assertTrue((RUNTIME/"vectors.db").exists())
    def test_rules_improve(self):
        index=VectorStore()
        query="口頭上台報告與問答的要求是什麼？"
        self.assertNotEqual(index.search(query,"baseline")[0]["id"],"S6")
        self.assertEqual(index.search(query,"improved")[0]["id"],"S6")
    def test_actual_mcp_transport(self):
        hits=asyncio.run(retrieve("S4 docker compose"))
        self.assertEqual(hits[0]["id"],"S4")
        self.assertIn("source",hits[0])

class AgentTests(unittest.IsolatedAsyncioTestCase):
    async def test_agent_multitool_confirmation_persist(self):
        state=await start("請查詢 S1 滿分需要什麼，再計算 12+8，並匯出結果")
        task_id=state["id"]
        output=RUNTIME/"exports"/f"{task_id}.txt"
        self.assertEqual(state["status"],"awaiting_confirmation")
        self.assertFalse(output.exists())
        self.assertEqual(state["steps"][0]["result"]["citations"][0]["id"],"S1")
        self.assertEqual(state["steps"][1]["result"]["value"],20)
        self.assertEqual(load(task_id)["status"],"awaiting_confirmation")
        no_decision=await resume(task_id)
        self.assertEqual(no_decision["status"],"awaiting_confirmation")
        self.assertFalse(output.exists())
        done=await resume(task_id,True)
        self.assertEqual(done["status"],"completed")
        self.assertTrue(output.exists())
        self.assertIn("12+8 = 20",output.read_text())
        self.assertLessEqual(done["index"],MAX_STEPS)
    async def test_denied_export(self):
        state=await start("計算 3+5，並匯出結果")
        task_id=state["id"]
        state=await resume(task_id,False)
        self.assertEqual(state["status"],"completed")
        self.assertFalse((RUNTIME/"exports"/f"{task_id}.txt").exists())
        await resume(task_id,True)
        self.assertFalse((RUNTIME/"exports"/f"{task_id}.txt").exists())
    async def test_resume_after_interruption_cannot_bypass_confirmation(self):
        state=await start("計算 2+3，並匯出結果")
        task_id=state["id"]
        state["status"]="running"
        state_path(task_id).write_text(json.dumps(state),encoding="utf-8")
        result=await resume(task_id,True)
        self.assertEqual(result["status"],"awaiting_confirmation")
        self.assertFalse((RUNTIME/"exports"/f"{task_id}.txt").exists())
    async def test_unknown_topic_abstains(self):
        state=await start("香蕉鳳梨芒果哈密瓜？")
        self.assertEqual(state["steps"][0]["result"]["citations"],[])
    async def test_invalid_ids(self):
        with self.assertRaises(ValueError):
            await resume("../../etc/passwd")
    async def test_step_bound(self):
        self.assertEqual(MAX_STEPS,4)
        s=await start("計算 2+3")
        self.assertLessEqual(s["index"],MAX_STEPS)
        self.assertEqual(s["steps"][0]["result"]["value"],5)

if __name__=="__main__": unittest.main()
