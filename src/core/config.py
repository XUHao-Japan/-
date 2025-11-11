import os
from typing import Optional
try:
    from llm.openai import OpenAIChat
    from llm.base import LLMProvider
    from llm.volces import VolcesChat
except ModuleNotFoundError:
    from src.llm.openai import OpenAIChat  # type: ignore
    from src.llm.base import LLMProvider  # type: ignore
    from src.llm.volces import VolcesChat  # type: ignore


def get_llm() -> Optional[LLMProvider]:
    provider = os.getenv("LLM_PROVIDER", "").strip().lower()
    if provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
        base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip()
        if not api_key:
            print("提示: 未检测到 OPENAI_API_KEY，LLM 总结将被跳过。")
            return None
        return OpenAIChat(api_key=api_key, model=model, base_url=base_url)
    if provider == "volces":
        # 支持两种密钥变量：VOLCES_API_KEY 或 ARK_API_KEY（别名）
        api_key = (os.getenv("VOLCES_API_KEY") or os.getenv("ARK_API_KEY") or "").strip()
        model = os.getenv("VOLCES_MODEL", "").strip()
        # 提供默认 Base 与默认 API Path，方便快速启用
        base_url = os.getenv("VOLCES_BASE_URL", "https://ark.cn-beijing.volces.com").strip()
        api_path = os.getenv("VOLCES_API_PATH", "/api/v3/chat/completions").strip()
        if not api_key or not model:
            print("提示: Volces(Ark) 配置不完整，需至少设置 MODEL 与 API KEY（VOLCES_API_KEY 或 ARK_API_KEY）。LLM 总结将被跳过。")
            return None
        return VolcesChat(api_key=api_key, model=model, base_url=base_url, api_path=api_path)
    # TODO: 添加 qwen / ernie / ollama 等适配
    return None
