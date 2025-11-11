import json
import os
import ssl
import urllib.request
from typing import Optional
try:
    from llm.base import LLMProvider
except ModuleNotFoundError:
    from src.llm.base import LLMProvider  # type: ignore


class VolcesChat(LLMProvider):
    def __init__(self, api_key: str, model: str, base_url: str, api_path: str, timeout: int = 30):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.api_path = api_path  # 例如: /api/v3/openai/v1/chat/completions（以官方文档为准）
        self.timeout = timeout

    def generate(self, system: Optional[str], user: str) -> str:
        url = f"{self.base_url}{self.api_path}"
        payload = {
            "model": self.model,
            "messages": [],
            "temperature": 0.2,
        }
        if system:
            payload["messages"].append({"role": "system", "content": system})
        payload["messages"].append({"role": "user", "content": user})

        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "User-Agent": "Mozilla/5.0",
            },
            method="POST",
        )

        # 代理与证书策略（与抓取器一致）：
        proxy = os.getenv("HTTP_PROXY") or os.getenv("HTTPS_PROXY")
        handlers = []
        if proxy:
            handlers.append(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))

        trust_all = os.getenv("TRUST_ALL_CERTS", "").strip() == "1"
        context = ssl._create_unverified_context() if trust_all else ssl.create_default_context()
        handlers.append(urllib.request.HTTPSHandler(context=context))
        opener = urllib.request.build_opener(*handlers)

        try:
            with opener.open(req, timeout=self.timeout) as resp:
                body = resp.read().decode("utf-8", errors="ignore")
                parsed = json.loads(body)
                # 假定 OpenAI 兼容返回结构，如不兼容可按官方返回结构调整解析
                return (
                    parsed.get("choices", [{}])[0]
                    .get("message", {})
                    .get("content", "")
                    .strip()
                )
        except Exception as e:
            return f"(Volces LLM调用失败: {e})"
