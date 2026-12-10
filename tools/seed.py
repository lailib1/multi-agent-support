"""初始化示例知识库与工单。"""

import json
import sys
from pathlib import Path

# 支持直接运行：python tools/seed.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools import db, kb

DEFAULT_KB = [
    {"id": "KB1001", "category": "售后", "question": "七天无理由退货的条件",
     "answer": "签收后7天内可申请无理由退货，商品需完好、不影响二次销售；定制类、生鲜类商品不支持。", "tags": ["退货", "无理由"]},
    {"id": "KB1002", "category": "售后", "question": "退款多久到账",
     "answer": "退款审核通过后按原支付路径退回，通常1-3个工作日到账，具体以银行或支付平台为准。", "tags": ["退款", "到账", "时效"]},
    {"id": "KB1003", "category": "售后", "question": "质量问题如何换货",
     "answer": "商品存在质量问题时支持换货，寄回运费由商家承担；请先在订单页提交换货申请并上传问题照片。", "tags": ["换货", "质量"]},
    {"id": "KB1004", "category": "物流", "question": "发货后物流长时间不更新",
     "answer": "发货后48小时如无物流更新，可联系在线客服申请查件，我们会向快递公司发起查询并同步进度。", "tags": ["物流", "查件", "不更新"]},
    {"id": "KB1005", "category": "物流", "question": "快递显示签收但未收到",
     "answer": "请先联系快递员核实签收情况；若48小时内仍未找到，可申请补发或退款，由商家与快递公司对接。", "tags": ["签收", "未收到", "丢件"]},
    {"id": "KB1006", "category": "支付", "question": "如何开具发票",
     "answer": "订单完成后可在订单详情页申请电子发票，填写抬头与税号，通常1-3个工作日发送至预留邮箱。", "tags": ["发票", "开票"]},
    {"id": "KB1007", "category": "支付", "question": "价格保护规则",
     "answer": "签收后15天内同一商品降价可申请差价补偿，需提供降价截图，优惠券与秒杀活动商品除外。", "tags": ["价保", "差价", "降价"]},
    {"id": "KB1008", "category": "账号", "question": "短信验证码登录失败怎么办",
     "answer": "请检查手机号是否正确、短信是否被拦截；仍无法登录可通过账号申诉找回，客服会人工核实身份。", "tags": ["登录", "验证码", "账号"]},
    {"id": "KB1009", "category": "支付", "question": "银行卡已扣款但订单显示未支付",
     "answer": "请勿重复支付，系统会在1小时内自动对账；超过1小时未恢复可联系客服提供扣款凭证加急处理。", "tags": ["扣款", "未支付", "支付失败"]},
    {"id": "KB1010", "category": "售后", "question": "优惠券使用规则",
     "answer": "优惠券不可叠加使用，每单限用一张；过期后不补发，具体适用范围以券面说明为准。", "tags": ["优惠券", "规则"]},
]

DEMO_TICKETS = [
    ("付款成功但订单显示未支付", "银行卡已扣款，订单页面一直显示待支付，请尽快核实。"),
    ("快递显示签收但没收到", "物流显示已签收，但我没有收到包裹，麻烦帮我查一下。"),
    ("想退货怎么操作", "商品买错了，还没拆封，想申请七天无理由退货。"),
    ("发票抬头填错了", "订单发票抬头填错了，能重新开一张吗？"),
    ("账号登录收不到验证码", "登录时一直收不到短信验证码，试了好几次都不行。"),
]


def seed_all():
    db.init_db()
    with open(kb_config_path(), "w", encoding="utf-8") as f:
        json.dump(DEFAULT_KB, f, ensure_ascii=False, indent=2)
    kb.reload_kb()
    for title, desc in DEMO_TICKETS:
        db.create_ticket(title, desc)
    return {"kb_entries": len(DEFAULT_KB), "tickets": len(DEMO_TICKETS)}


def kb_config_path():
    from config import KB_PATH
    return KB_PATH


if __name__ == "__main__":
    print(seed_all())
