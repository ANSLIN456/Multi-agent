"""
Free web search using DuckDuckGo (no API key required).
"""

try:
    from ddgs import DDGS  # current package name
except ImportError:
    from duckduckgo_search import DDGS  # fallback for older installs
from config import MAX_SEARCH_RESULTS


def web_search(query: str) -> str:
    """Run a DuckDuckGo search and return a formatted string of results."""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=MAX_SEARCH_RESULTS))
    except Exception as e:
        return f"[search error: {e}]"

    if not results:
        return "[no results found]"

    formatted = []
    for i, r in enumerate(results, 1):
        title = r.get("title", "")
        body = r.get("body", "")
        href = r.get("href", "")
        formatted.append(f"{i}. {title}\n   {body}\n   Source: {href}")
    return "\n\n".join(formatted)
