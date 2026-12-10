"""全局配置：环境变量、路径与 Agent 模式。"""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

DATA_DIR = Path(os.getenv("DATA_DIR", str(ROOT / "data")))
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = Path(os.getenv("TICKET_DB_PATH", str(DATA_DIR / "tickets.db")))
KB_PATH = Path(os.getenv("KB_PATH", str(DATA_DIR / "knowledge_base.json")))

# LLM：任意 OpenAI 兼容端点
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com/v1")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-chat")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.2"))

# auto: 有 Key 走 LLM；live: 强制 LLM；mock: 强制规则引擎
AGENT_MODE = os.getenv("AGENT_MODE", "auto").lower()

# BM25 相关度阈值：低于该分数视为噪声，不进入证据链（触发转人工）
KB_MIN_SCORE = float(os.getenv("KB_MIN_SCORE", "4.0"))


def llm_enabled() -> bool:
    if AGENT_MODE == "mock":
        return False
    if AGENT_MODE == "live" and not LLM_API_KEY:
        raise RuntimeError("AGENT_MODE=live 但未配置 LLM_API_KEY")
    return bool(LLM_API_KEY)
