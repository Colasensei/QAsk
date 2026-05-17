"""必应搜索工具 - 使用 Azure Bing Web Search API v7"""

import json
import sys
from typing import Any
from urllib.parse import quote

from ..config import get as get_config

# 缓存搜索结果，避免重复请求
_search_cache: dict[str, list[dict]] = {}


def _bing_search(query: str, count: int = 10) -> list[dict]:
    """执行必应搜索

    Args:
        query: 搜索关键词
        count: 返回结果数量（默认 10，最大 50）

    Returns:
        搜索结果列表，每项包含 title, url, snippet
    """
    # 检查缓存
    cache_key = f"{query}:{count}"
    if cache_key in _search_cache:
        return _search_cache[cache_key]

    api_key = get_config("bing_api_key", "")
    if not api_key:
        return [{"error": "未配置必应搜索 API 密钥。请运行: tellme config set bing_api_key <你的密钥>"}]

    try:
        import requests
    except ImportError:
        return [{"error": "缺少 requests 库，请安装: pip install requests"}]

    headers = {"Ocp-Apim-Subscription-Key": api_key}
    params = {"q": query, "count": min(count, 50), "mkt": "zh-CN"}

    try:
        resp = requests.get(
            "https://api.bing.microsoft.com/v7.0/search",
            headers=headers,
            params=params,
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()

        results = []
        for item in data.get("webPages", {}).get("value", []):
            results.append({
                "title": item.get("name", ""),
                "url": item.get("url", ""),
                "snippet": item.get("snippet", ""),
            })

        # 缓存结果
        _search_cache[cache_key] = results
        return results

    except Exception as e:
        return [{"error": f"搜索请求失败: {e}"}]


bing_search_tool = {
    "name": "web_search",
    "desc": "必应搜索",
    "schema": {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "使用必应搜索互联网，获取最新的网页信息。当你需要了解当前事件、查找资料或验证信息时使用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "搜索关键词，尽量精确",
                    },
                    "count": {
                        "type": "integer",
                        "description": "返回结果数量（默认 10）",
                        "default": 10,
                    },
                },
                "required": ["query"],
            },
        },
    },
    "fn": lambda query, count=10: _bing_search(query, count),
}
