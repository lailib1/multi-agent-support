"""业务能力层：Agent 工具与 MCP 工具共用的同一套实现。"""

from tools import db, kb


def search_kb(query, top_k=3):
    return kb.get_kb().search(query, top_k)


def get_ticket(ticket_id):
    return db.get_ticket(ticket_id)


def create_ticket(title, description, customer=""):
    return db.create_ticket(title, description, customer)


def update_ticket(ticket_id, **fields):
    return db.update_ticket(ticket_id, **fields)


def list_tickets(limit=50):
    return db.list_tickets(limit)
