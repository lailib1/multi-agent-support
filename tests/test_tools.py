import pytest

from tools import db, kb
from tools.seed import seed_all


def setup_function():
    seed_all()


def test_kb_search_returns_relevant_entry():
    hits = kb.get_kb().search("退款多久到账", 3)
    assert hits, "知识库检索应有命中"
    assert hits[0]["id"] in {"KB1002", "KB1001"}


def test_ticket_whitelist_blocks_unknown_fields():
    tid = db.create_ticket("测试工单", "测试描述")
    assert db.update_ticket(tid, category="售后")
    with pytest.raises(ValueError):
        db.update_ticket(tid, title="不允许修改")
    with pytest.raises(ValueError):
        db.update_ticket(tid, priority=99)


def test_priority_bounds():
    tid = db.create_ticket("测试工单2", "测试描述")
    db.update_ticket(tid, priority=8)
    assert db.get_ticket(tid)["priority"] == 8
