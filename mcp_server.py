"""MCP 工具服务：把业务能力暴露为标准 MCP 工具，供任意 MCP 客户端调用。

用法（stdio）：
    python mcp_server.py
接入 Claude Code：
    claude mcp add support-tools -- python D:/projects/multi-agent-support/mcp_server.py
"""

from fastmcp import FastMCP

from tools import db, service

db.init_db()
mcp = FastMCP("support-tools")


@mcp.tool
def search_kb(query: str, top_k: int = 3) -> list:
    """检索客服知识库，返回最相关条目（含相关度得分与条目 ID）。"""
    return service.search_kb(query, top_k)


@mcp.tool
def get_ticket(ticket_id: int) -> dict:
    """按 ID 查询工单详情。"""
    return service.get_ticket(ticket_id) or {}


@mcp.tool
def list_tickets(limit: int = 20) -> list:
    """列出最近的工单。"""
    return service.list_tickets(limit)


@mcp.tool
def create_ticket(title: str, description: str, customer: str = "") -> dict:
    """新建一条客服工单，返回工单 ID。"""
    return {"ticket_id": service.create_ticket(title, description, customer)}


if __name__ == "__main__":
    mcp.run()
