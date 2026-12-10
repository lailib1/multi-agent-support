"""Supervisor 与各 Worker 节点的实现。

设计：Supervisor 使用确定性策略路由（可测试、可审计），
分析/答复类节点在配置了 LLM 时走大模型，否则走规则引擎（mock）。
"""

import json

from agent.llm import get_llm
from tools import service

CATEGORY_RULES = {
    "退款": "售后", "退货": "售后", "换货": "售后", "发票": "支付",
    "物流": "物流", "快递": "物流", "发货": "物流", "签收": "物流",
    "支付": "支付", "扣款": "支付", "付款": "支付", "价格": "支付", "价保": "支付",
    "账号": "账号", "登录": "账号", "密码": "账号", "验证码": "账号",
}

GROUP_MAP = {
    "售后": "售后组", "物流": "物流组", "支付": "财务组",
    "账号": "技术支持组", "商品": "商品组", "其他": "综合组",
}

URGENT_WORDS = ["投诉", "监管", "报警", "曝光", "律师", "资金", "扣款", "重复支付"]


def supervisor_node(state):
    """路由策略：按完成度决定下一个节点（确定性，便于审计与测试）。"""
    if not state.get("category"):
        nxt = "triage"
    elif state.get("evidence") is None:
        nxt = "kb"
    elif state.get("answer") is None:
        nxt = "answer"
    else:
        nxt = "end"
    steps = state.get("steps", []) + [f"supervisor → {nxt}"]
    return {"route": nxt, "steps": steps}


def _rule_triage(state):
    text = state["title"] + " " + state["description"]
    category = "其他"
    for kw, cat in CATEGORY_RULES.items():
        if kw in text:
            category = cat
            break
    priority = 7 if any(w in text for w in URGENT_WORDS) else 4
    return category, priority


def triage_node(state):
    """分诊 Worker：输出 category / priority / 分派组。"""
    category, priority = _rule_triage(state)
    mode = "规则"
    llm = get_llm()
    if llm is not None:
        try:
            prompt = (
                "你是客服工单分诊助手。根据工单内容输出 JSON："
                '{"category": "售后|物流|支付|账号|商品|其他", "priority": 1-10}。'
                "只输出 JSON，不要解释。\n"
                f"标题：{state['title']}\n描述：{state['description']}"
            )
            out = llm.invoke(prompt).content
            data = json.loads(out[out.find("{"): out.rfind("}") + 1])
            category = data.get("category") or category
            priority = int(data.get("priority", priority))
            mode = "LLM"
        except Exception:
            pass  # LLM 失败自动降级规则引擎
    group = GROUP_MAP.get(category, "综合组")
    steps = state.get("steps", []) + [f"triage({mode}) → {category} / P{priority} / {group}"]
    return {"category": category, "priority": priority, "group": group, "steps": steps}


def kb_node(state):
    """知识库 Worker：BM25 检索，返回命中条目（含条目 id 供引用）。"""
    query = state["title"] + " " + state["description"]
    hits = service.search_kb(query, top_k=3)
    steps = state.get("steps", []) + [f"kb_search → 命中 {len(hits)} 条"]
    return {"evidence": hits, "steps": steps}


def answer_node(state):
    """答复 Worker：仅依据知识库证据生成答复；无证据则转人工。"""
    evidence = state.get("evidence") or []
    if not evidence:
        steps = state.get("steps", []) + ["answer → 无知识库依据，转人工"]
        return {
            "answer": "知识库中没有对应政策，建议转人工确认。",
            "escalate": True,
            "steps": steps,
        }

    mode = "规则"
    answer = (
        f"您好，关于您反馈的问题，根据知识库条目《{evidence[0]['question']}》"
        f"[{evidence[0]['id']}]：{evidence[0]['answer']}"
        "（涉及资金或账号安全的工单建议人工复核）"
    )
    llm = get_llm()
    if llm is not None:
        try:
            ctx = "\n".join(f"[{e['id']}] {e['question']}：{e['answer']}" for e in evidence)
            prompt = (
                "你是电商客服，只能依据下面的知识库条目回答，回答必须引用条目 ID，"
                "不得编造政策。用简洁中文给出建议答复。\n"
                f"知识库：\n{ctx}\n"
                f"工单标题：{state['title']}\n工单描述：{state['description']}"
            )
            answer = llm.invoke(prompt).content
            mode = "LLM"
        except Exception:
            pass  # 降级

    steps = state.get("steps", []) + [f"answer({mode}) → 引用 {evidence[0]['id']}"]
    return {"answer": answer, "escalate": False, "steps": steps}


def escalate_node(state):
    steps = state.get("steps", []) + ["escalate → 转人工"]
    return {
        "answer": "该工单涉及敏感或复杂问题，已标记转人工处理。",
        "escalate": True,
        "steps": steps,
    }


def finalize_node(state):
    """收尾：把结论写回工单库（字段白名单由 db 层保证）。"""
    escalate = bool(state.get("escalate"))
    service.update_ticket(
        state["ticket_id"],
        category=state.get("category", "其他"),
        priority=state.get("priority", 0),
        group_name=state.get("group", "综合组"),
        suggested_answer=state.get("answer", ""),
        escalate=escalate,
        status="escalated" if escalate else "processed",
    )
    steps = state.get("steps", []) + ["finalize → 结论已写回工单库"]
    return {"steps": steps}
