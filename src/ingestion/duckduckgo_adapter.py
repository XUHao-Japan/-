import os
import ssl
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from typing import List, Dict


DDG_HTML = "https://duckduckgo.com/html/?q={q}&kl=cn-zh"


class DuckParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.items: List[Dict] = []
        self._current: Dict = {}
        self._in_result = False
        self._capture_title = False
        self._capture_snippet = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = (attrs.get("class") or "")
        # DuckDuckGo 有时会为元素附加多个类名，这里使用“包含匹配”而非严格等于
        has_class = lambda name: (name in classes.split()) or (name in classes)
        if tag == "a" and has_class("result__a"):
            self._in_result = True
            self._current = {"title": "", "link": "", "snippet": ""}
            self._current["link"] = attrs.get("href", "")
            self._capture_title = True
        if tag == "p" and has_class("result__snippet"):
            self._capture_snippet = True

    def handle_endtag(self, tag):
        if tag == "a" and self._capture_title:
            self._capture_title = False
        if tag == "p" and self._capture_snippet:
            self._capture_snippet = False
            if self._in_result and self._current:
                self.items.append(self._current)
                self._current = {}
                self._in_result = False

    def handle_data(self, data):
        if self._capture_title and self._current is not None:
            self._current["title"] += data.strip()
        if self._capture_snippet and self._current is not None:
            self._current["snippet"] += data.strip()


def fetch(url: str, timeout=15) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
            # 提高中文结果与页面兼容性
            "Accept-Language": "zh-CN,zh;q=0.9",
            # 某些场景下 DuckDuckGo 需要合适的 Referer
            "Referer": "https://duckduckgo.com/html/",
        },
    )

    # 代理支持（如设置 HTTP_PROXY/HTTPS_PROXY 环境变量）
    proxy = os.getenv("HTTP_PROXY") or os.getenv("HTTPS_PROXY")
    handlers = []
    if proxy:
        handlers.append(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))

    # SSL 证书策略：如设置 TRUST_ALL_CERTS=1，则不验证证书（仅用于受限网络环境）
    trust_all = os.getenv("TRUST_ALL_CERTS", "").strip() == "1"
    context = ssl._create_unverified_context() if trust_all else ssl.create_default_context()
    handlers.append(urllib.request.HTTPSHandler(context=context))

    opener = urllib.request.build_opener(*handlers)

    with opener.open(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def search_domain(query: str, domain: str) -> List[Dict]:
    q = f"site:{domain} {query}"
    url = DDG_HTML.format(q=urllib.parse.quote(q))
    html = fetch(url)
    parser = DuckParser()
    parser.feed(html)
    results = []
    for item in parser.items:
        results.append(
            {
                "source": domain,
                "title": item.get("title", ""),
                "snippet": item.get("snippet", ""),
                "url": item.get("link", ""),
            }
        )
    return results[:20]
