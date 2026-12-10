"""FastAPI 应用层：工单 API + Agent 调度 + SSE 流式输出。"""

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

from agent.graph import graph
from config import AGENT_MODE
from tools import db, service

db.init_db()
app = FastAPI(title="多智能体客服平台", version="0.1.0")
STATIC = Path(__file__).resolve().parent / "static"


class TicketIn(BaseModel):
    title: str
    description: str
    customer: str = ""


def _initial_state(tid: int, title: str, description: str) -> dict:
    return {"ticket_id": tid, "title": title, "description": description, "steps": []}


def _graph_config(tid: int) -> dict:
    return {"configurable": {"thread_id": f"ticket-{tid}"}}


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


@app.get("/api/health")
def health():
    return {"status": "ok", "agent_mode": AGENT_MODE}


@app.post("/api/tickets")
def create_ticket(t: TicketIn):
    tid = service.create_ticket(t.title, t.description, t.customer)
    result = graph.invoke(_initial_state(tid, t.title, t.description), _graph_config(tid))
    return {"ticket_id": tid, "result": result}


@app.get("/api/tickets")
def list_tickets(limit: int = 50):
    return service.list_tickets(limit)


@app.get("/api/tickets/{ticket_id}")
def get_ticket(ticket_id: int):
    return service.get_ticket(ticket_id) or {}


@app.post("/api/tickets/stream")
async def create_ticket_stream(t: TicketIn):
    """新建工单并以 SSE 推送 Agent 的处理轨迹与最终答复。"""
    tid = service.create_ticket(t.title, t.description, t.customer)

    async def gen():
        last = 0
        final = {}
        async for snapshot in graph.astream(
            _initial_state(tid, t.title, t.description), _graph_config(tid), stream_mode="values"
        ):
            final = snapshot
            steps = snapshot.get("steps") or []
            for s in steps[last:]:
                yield _sse("step", {"step": s})
            last = len(steps)
        yield _sse("answer", {
            "ticket_id": tid,
            "answer": final.get("answer", ""),
            "category": final.get("category", ""),
            "priority": final.get("priority", 0),
            "group": final.get("group", ""),
            "escalate": bool(final.get("escalate")),
            "steps": final.get("steps", []),
        })
        yield _sse("done", {})

    return StreamingResponse(gen(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache"})
