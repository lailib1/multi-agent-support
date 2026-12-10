"""LangGraph 状态定义。"""

from typing import Annotated, TypedDict

from langgraph.graph.message import add_messages


class TicketState(TypedDict, total=False):
    ticket_id: int
    title: str
    description: str
    route: str          # 下一个节点
    category: str
    priority: int
    group: str
    evidence: list      # 知识库命中
    answer: str
    escalate: bool      # 是否需要转人工
    steps: list         # 审计轨迹
    messages: Annotated[list, add_messages]
