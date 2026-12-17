"""MCP server that lets an MCP client search the code knowledge graph."""
from mcp.server.fastmcp import FastMCP

import retriever

server = FastMCP("agentforge")


@server.tool()
def search_code(query: str) -> str:
    """Find functions in the knowledge folder related to the query."""
    return retriever.search(query) or "No match found."


if __name__ == "__main__":
    server.run()
