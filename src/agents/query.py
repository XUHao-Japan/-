import asyncio
from typing import List, Dict
try:
    from ingestion.duckduckgo_adapter import search_domain
except ModuleNotFoundError:
    from src.ingestion.duckduckgo_adapter import search_domain  # type: ignore


async def query_search_sources(query: str, domain: str) -> List[Dict]:
    loop = asyncio.get_event_loop()
    results = await loop.run_in_executor(None, search_domain, query, domain)
    return results
