"""LangGraph 多智能体编排：Supervisor + 3 个 Worker + 收尾节点。"""

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from agent.nodes import (answer_node, escalate_node, finalize_node, kb_node,
                         supervisor_node, triage_node)
from agent.state import TicketState


def build_graph():
    g = StateGraph(TicketState)

    g.add_node("supervisor", supervisor_node)
    g.add_node("triage", triage_node)
    g.add_node("kb", kb_node)
    g.add_node("answer", answer_node)
    g.add_node("escalate", escalate_node)
    g.add_node("finalize", finalize_node)

    g.add_edge(START, "supervisor")
    g.add_conditional_edges(
        "supervisor",
        lambda s: s["route"],
        {
            "triage": "triage",
            "kb": "kb",
            "answer": "answer",
            "escalate": "escalate",
            "end": "finalize",
        },
    )
    g.add_edge("triage", "supervisor")
    g.add_edge("kb", "supervisor")
    g.add_edge("answer", "supervisor")
    g.add_edge("escalate", "finalize")
    g.add_edge("finalize", END)

    return g.compile(checkpointer=MemorySaver())


graph = build_graph()
