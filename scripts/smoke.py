"""冒烟测试：调用 SSE 流式接口，打印处理轨迹。"""

import httpx

with httpx.Client(timeout=60) as c:
    print("health:", c.get("http://127.0.0.1:8000/api/health").json())
    with c.stream(
        "POST",
        "http://127.0.0.1:8000/api/tickets/stream",
        json={
            "title": "银行卡已扣款但订单显示未支付",
            "description": "扣款成功，订单页面一直显示待支付，请尽快核实。",
        },
    ) as r:
        for line in r.iter_lines():
            if line:
                print(line)
