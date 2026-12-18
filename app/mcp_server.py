"""A real local Model Context Protocol server, using official MCP SDK stdio."""
from mcp.server.fastmcp import FastMCP
from .vector_store import VectorStore

server=FastMCP("route-a-rubric")

@server.tool()
def search_rubric(query: str, version: str = "improved") -> list[dict]:
    """Retrieve ranked rubric passages from the local vector database."""
    if not query.strip() or len(query)>2000:
        raise ValueError("query must be between 1 and 2000 characters")
    return VectorStore().search(query,version=version,k=3)

if __name__=="__main__":
    server.run(transport="stdio")
