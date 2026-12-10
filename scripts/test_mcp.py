"""验证 MCP Server：列出工具并实际调用一次。"""

import asyncio
import json

from fastmcp import Client


async def main():
    async with Client("mcp_server.py") as client:
        tools = await client.list_tools()
        print("TOOLS:", [t.name for t in tools])
        res = await client.call_tool("search_kb", {"query": "退款多久到账", "top_k": 2})
        data = res.data if res.data is not None else [c.text for c in res.content]
        print("RESULT:", json.dumps(data, ensure_ascii=False)[:300])


if __name__ == "__main__":
    asyncio.run(main())
