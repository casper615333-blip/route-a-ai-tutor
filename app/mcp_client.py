import json
import os
import sys
from datetime import timedelta
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from .config import ROOT

async def retrieve(query, version="improved"):
    params=StdioServerParameters(command=sys.executable,args=["-m","app.mcp_server"],cwd=ROOT,env={**os.environ,"PYTHONUNBUFFERED":"1"})
    async with stdio_client(params) as (reader,writer):
        async with ClientSession(reader,writer,read_timeout_seconds=timedelta(seconds=20)) as session:
            await session.initialize()
            result=await session.call_tool("search_rubric",{"query":query,"version":version})
            if result.isError:
                raise RuntimeError("MCP retrieval failed")
            # The SDK supports structured output; also handle text output.
            data=result.structuredContent
            if isinstance(data,dict) and "result" in data: return data["result"]
            if isinstance(data,list): return data
            parsed=[json.loads(c.text) for c in result.content if getattr(c,"type","")=="text"]
            if len(parsed)==1 and isinstance(parsed[0],list): return parsed[0]
            return parsed
