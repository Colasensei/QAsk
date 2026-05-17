"""百度搜索工具 - 解析百度搜索结果页"""

import re
from typing import Any
from urllib.parse import quote

# 缓存搜索结果
_search_cache: dict[str, list[dict]] = {}


def _baidu_search(query: str, count: int = 10) -> list[dict]:
    """执行百度搜索（通过解析搜索结果页）

    Args:
        query: 搜索关键词
        count: 返回结果数量（默认 10）

    Returns:
        搜索结果列表
    """
    cache_key = f"baidu:{query}:{count}"
    if cache_key in _search_cache:
        return _search_cache[cache_key]

    try:
        import requests
    except ImportError:
        return [{"error": "缺少 requests 库，请安装: pip install requests"}]

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9",
    }

    try:
        url = f"https://www.baidu.com/s?wd={quote(query)}&rn={min(count, 50)}"
        resp = requests.get(url, headers=headers, timeout=15)
        resp.encoding = "utf-8"
        html = resp.text

        results = _parse_baidu_results(html)

        if not results:
            return [{"error": "百度搜索未返回结果，页面可能被反爬拦截"}]

        _search_cache[cache_key] = results
        return results[:count]

    except Exception as e:
        return [{"error": f"百度搜索请求失败: {e}"}]


def _parse_baidu_results(html: str) -> list[dict]:
    """解析百度搜索结果 HTML"""
    results = []

    # 百度搜索结果在 <div class="result" ...> 或 <div class="c-container" ...> 中
    # 尝试多种匹配模式

    # 模式1: 新版百度结果
    pattern1 = re.compile(
        r'<div[^>]*class="[^"]*result[^"]*c-container[^"]*"[^>]*>.*?'
        r'<h3[^>]*>.*?<a[^>]*href="(https?://[^"]+)"[^>]*>(.*?)</a>.*?'
        r'<span[^>]*class="[^"]*content-right_[^"]*"[^>]*>(.*?)</span>',
        re.DOTALL,
    )

    # 模式2: 通用模式 - 找 h3 > a 标签
    blocks = re.split(r'<div[^>]*class="[^"]*result[^"]*"', html)[1:]

    for block in blocks[:20]:
        # 提取标题和链接
        title_match = re.search(
            r'<h3[^>]*>.*?<a[^>]*href="(https?://[^"]+)"[^>]*>(.*?)</a>',
            block, re.DOTALL,
        )
        if not title_match:
            continue

        url = title_match.group(1)
        title = re.sub(r'<[^>]+>', '', title_match.group(2)).strip()
        title = re.sub(r'\s+', ' ', title)

        if not title or not url:
            continue

        # 提取摘要 - 找 <span class="content-right_XXX"> 或普通文本
        snippet = ""
        snippet_match = re.search(
            r'<span[^>]*class="[^"]*content-right_[^"]*"[^>]*>(.*?)</span>',
            block, re.DOTALL,
        )
        if snippet_match:
            snippet = re.sub(r'<[^>]+>', '', snippet_match.group(1)).strip()

        # 如果没有找到摘要，尝试找普通文本块
        if not snippet:
            abstract_match = re.search(
                r'<div[^>]*class="[^"]*c-abstract[^"]*"[^>]*>(.*?)</div>',
                block, re.DOTALL,
            )
            if abstract_match:
                snippet = re.sub(r'<[^>]+>', '', abstract_match.group(1)).strip()

        snippet = re.sub(r'\s+', ' ', snippet)

        results.append({
            "title": title,
            "url": url,
            "snippet": snippet[:300],
            "source": "baidu",
        })

    # 如果上面的模式没找到结果，尝试更通用的提取
    if not results:
        # 直接从 HTML 中提取所有 h3 > a
        all_links = re.findall(
            r'<h3[^>]*>.*?<a[^>]*href="(https?://www\.baidu\.com/l\?[^"]+)"[^>]*>'
            r'(.*?)</a>',
            html, re.DOTALL,
        )
        seen_titles = set()
        for url, title_html in all_links[:count]:
            title = re.sub(r'<[^>]+>', '', title_html).strip()
            title = re.sub(r'\s+', ' ', title)
            if title and title not in seen_titles:
                seen_titles.add(title)
                results.append({
                    "title": title,
                    "url": url,
                    "snippet": "",
                    "source": "baidu",
                })

    return results


baidu_search_tool = {
    "name": "baidu_search",
    "desc": "百度搜索",
    "schema": {
        "type": "function",
        "function": {
            "name": "baidu_search",
            "description": "使用百度搜索引擎搜索互联网，获取最新的中文网页信息。适合查找中文资料、国内新闻等。",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "搜索关键词",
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
    "fn": lambda query, count=10: _baidu_search(query, count),
}
