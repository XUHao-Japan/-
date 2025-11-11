import re
from collections import Counter
from typing import List, Dict, Optional
try:
    from llm.base import LLMProvider
except ModuleNotFoundError:
    from src.llm.base import LLMProvider  # type: ignore


CN_RE = re.compile(r"[\u4e00-\u9fff]+")
POSITIVE = {"利好","成功","提升","增长","创新","领先","突破","改善","优化","积极","赞"}
NEGATIVE = {"风险","下滑","质疑","投诉","危机","负面","争议","下降","问题","不佳","失败"}


def tokenize(text: str):
    tokens = CN_RE.findall(text)
    return tokens


def simple_sentiment(text: str) -> int:
    tks = tokenize(text)
    pos = sum(1 for t in tks if t in POSITIVE)
    neg = sum(1 for t in tks if t in NEGATIVE)
    return 1 if pos > neg else (-1 if neg > pos else 0)


def _llm_summary(query: str, items: List[Dict], llm: LLMProvider) -> str:
    sample = items[:12]
    lines = [f"研究主题：{query}", "线索（标题/摘要/链接）："]
    for i in sample:
        title = (i.get("title", "") or "")[:120]
        snippet = (i.get("snippet", "") or "")[:200]
        url = i.get("url", "") or ""
        lines.append(f"- 标题：{title}\n  摘要：{snippet}\n  链接：{url}")
    user = "\n".join(lines)
    system = (
        "你是资深舆情分析师。请基于线索生成结构化中文报告："
        "包含 摘要、关键议题、情感与风险点、平台差异、建议与下一步。"
        "引用时尽量指向线索，避免臆断。字数控制在 600-900。"
    )
    return llm.generate(system, user)


def build_markdown_report(query: str, items: List[Dict], llm: Optional[LLMProvider] = None) -> str:
    domains = Counter([i.get("source", "unknown") for i in items])
    sentiments = Counter([simple_sentiment((i.get("title") or "") + (i.get("snippet") or "")) for i in items])
    tokens: List[str] = []
    for i in items:
        tokens += tokenize((i.get("title") or "") + (i.get("snippet") or ""))
    top_tokens = Counter(tokens).most_common(20)

    lines: List[str] = []
    lines.append(f"# 舆情研究报告：{query}")
    lines.append("")
    lines.append("## 概要")
    lines.append(f"- 数据源数：{len(domains)} 站点")
    lines.append(f"- 命中条目：{len(items)} 条")
    lines.append(f"- 情感分布：正向 {sentiments.get(1,0)} / 中性 {sentiments.get(0,0)} / 负向 {sentiments.get(-1,0)}")
    lines.append("")
    lines.append("## 站点覆盖")
    for d, c in domains.most_common():
        lines.append(f"- {d}: {c} 条")
    lines.append("")
    lines.append("## 关键词")
    lines.append("- " + "、".join([f"{w}({n})" for w, n in top_tokens]))
    lines.append("")
    lines.append("## 线索列表（标题 / 摘要 / 链接）")
    for idx, i in enumerate(items, start=1):
        title = i.get('title') or "(无标题)"
        snippet = i.get('snippet') or "(无摘要)"
        url = i.get('url') or ""
        lines.append(f"- [{idx}] {title}")
        lines.append(f"  - 摘要：{snippet}")
        lines.append(f"  - 链接：{url}")
    lines.append("")
    lines.append("## 初步结论与建议")
    lines.append("- 本报告基于公开搜索结果标题/摘要，适合趋势线索与话题聚合。")
    lines.append("- 如需评论层与多模态解析：建议启用站点适配器与媒体处理模块。")
    lines.append("- 进一步质量提升：添加 Cookie 适配（微博/微信）、站点 API 或 RSS、扩展实体识别与聚类。")
    lines.append("")

    if llm is not None:
        lines.append("## LLM 深度总结")
        lines.append(_llm_summary(query, items, llm))
        lines.append("")

    return "\n".join(lines)
