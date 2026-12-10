"""SQLite 工单库：字段白名单更新，防止 Agent 越权改库。"""

import sqlite3

from config import DB_PATH

# Agent 只允许修改这些字段
TICKET_FIELDS = {"category", "priority", "group_name", "status",
                 "suggested_answer", "reason", "escalate"}


def _conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    with _conn() as c:
        c.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                customer TEXT DEFAULT '',
                status TEXT DEFAULT 'open',
                category TEXT DEFAULT '',
                priority INTEGER DEFAULT 0,
                group_name TEXT DEFAULT '',
                suggested_answer TEXT DEFAULT '',
                reason TEXT DEFAULT '',
                escalate INTEGER DEFAULT 0,
                created_at TEXT DEFAULT (datetime('now', 'localtime')),
                updated_at TEXT DEFAULT (datetime('now', 'localtime'))
            )
        """)


def create_ticket(title, description, customer=""):
    with _conn() as c:
        cur = c.execute(
            "INSERT INTO tickets (title, description, customer) VALUES (?, ?, ?)",
            (title, description, customer),
        )
        return cur.lastrowid


def get_ticket(ticket_id):
    with _conn() as c:
        c.row_factory = sqlite3.Row
        row = c.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
        return dict(row) if row else None


def update_ticket(ticket_id, **fields):
    unknown = set(fields) - TICKET_FIELDS
    if unknown:
        raise ValueError(f"不允许修改的字段: {sorted(unknown)}")
    if "priority" in fields:
        p = int(fields["priority"])
        if not 0 <= p <= 10:
            raise ValueError("priority 必须在 0-10 之间")
        fields["priority"] = p
    if "escalate" in fields:
        fields["escalate"] = 1 if fields["escalate"] else 0
    if not fields:
        return False
    sets = ", ".join(f"{k} = ?" for k in fields)
    vals = list(fields.values()) + [ticket_id]
    with _conn() as c:
        c.execute(
            f"UPDATE tickets SET {sets}, updated_at = datetime('now', 'localtime') WHERE id = ?",
            vals,
        )
    return True


def list_tickets(limit=50):
    with _conn() as c:
        c.row_factory = sqlite3.Row
        rows = c.execute(
            "SELECT * FROM tickets ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(r) for r in rows]
