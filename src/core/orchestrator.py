import asyncio
try:
    from agents.query import query_search_sources
    from agents.report import build_markdown_report
    from core.config import get_llm
except ModuleNotFoundError:
    # 兼容通过包名导入（如 uvicorn 加载 src.app.server:app）
    from src.agents.query import query_search_sources  # type: ignore
    from src.agents.report import build_markdown_report  # type: ignore
    from src.core.config import get_llm  # type: ignore


async def run_job(query: str, report_path: str):
    sources = [
        "weibo.com",
        "zhihu.com",
        "bilibili.com",
        "tieba.baidu.com",
        "news.qq.com",
        "163.com",
    ]
    tasks = [query_search_sources(query, domain) for domain in sources]
    results = await asyncio.gather(*tasks)
    flat = [item for sub in results for item in sub]

    llm = get_llm()
    content = build_markdown_report(query, flat, llm=llm)

    with open(report_path, "w", encoding="utf-8") as f:
        f.write(content)
