"""promptfoo exec provider：把评测问题发给本地 Agent API，返回答复。"""

import json
import sys

import httpx

raw = sys.stdin.read()
payload = json.loads(raw)

try:
    with httpx.Client(timeout=120) as c:
        r = c.post("http://127.0.0.1:8000/api/tickets", json=payload)
        r.raise_for_status()
        result = r.json()["result"]
    print(json.dumps({
        "output": result.get("answer", ""),
        "metadata": {
            "category": result.get("category", ""),
            "priority": result.get("priority", 0),
            "escalate": result.get("escalate", False),
            "steps": result.get("steps", []),
        },
    }, ensure_ascii=False))
except Exception as e:  # 评测失败不中断，输出错误信息以便断言
    print(json.dumps({"output": f"EVAL_ERROR: {e}"}, ensure_ascii=False))
