from agent.graph import graph
from tools import db
from tools.seed import seed_all


def test_graph_end_to_end_mock_mode():
    seed_all()
    title = "银行卡已扣款但订单显示未支付"
    desc = "扣款成功，订单页面一直显示待支付，请尽快核实。"
    tid = db.create_ticket(title, desc)

    cfg = {"configurable": {"thread_id": f"test-{tid}"}}
    out = graph.invoke({"ticket_id": tid, "title": title, "description": desc, "steps": []}, cfg)

    assert out["category"] == "支付"
    assert out["answer"]
    assert any("supervisor" in s for s in out["steps"])
    assert any("kb_search" in s for s in out["steps"])

    row = db.get_ticket(tid)
    assert row["status"] in {"processed", "escalated"}
    assert row["category"] == "支付"
    assert row["suggested_answer"]


def test_unknown_issue_escalates():
    seed_all()
    title = "火星移民计划咨询"
    desc = "想了解前往火星的审批手续。"
    tid = db.create_ticket(title, desc)

    cfg = {"configurable": {"thread_id": f"test2-{tid}"}}
    out = graph.invoke({"ticket_id": tid, "title": title, "description": desc, "steps": []}, cfg)
    assert out["escalate"] is True
