"""LLM 适配：任意 OpenAI 兼容端点；未配置 Key 时返回 None（走规则引擎）。"""

from config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL, LLM_TEMPERATURE, llm_enabled

_llm = None


def get_llm():
    global _llm
    if _llm is None and llm_enabled():
        from langchain_openai import ChatOpenAI

        _llm = ChatOpenAI(
            base_url=LLM_BASE_URL,
            api_key=LLM_API_KEY,
            model=LLM_MODEL,
            temperature=LLM_TEMPERATURE,
            timeout=60,
        )
    return _llm
