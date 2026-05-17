"""网页内容抓取工具 — 提取纯文本内容"""

import re
from typing import Any


def _strip_html(html: str) -> str:
    """将 HTML 转为纯文本，保留基本结构"""
    # 移除 script 和 style 块
    html = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.IGNORECASE)
    html = re.sub(r'<style[^>]*>.*?</style>', '', html, flags=re.DOTALL | re.IGNORECASE)
    # 移除注释
    html = re.sub(r'<!--.*?-->', '', html, flags=re.DOTALL)
    # 块级标签换行
    html = re.sub(r'</?(?:div|p|h[1-6]|li|tr|br|blockquote|section|article|nav|header|footer)[^>]*>',
                  '\n', html, flags=re.IGNORECASE)
    # 移除剩余标签
    html = re.sub(r'<[^>]+>', '', html)
    # 解码 HTML 实体
    html = html.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
    html = html.replace('&nbsp;', ' ').replace('&quot;', '"').replace('&#39;', "'")
    # 合并空白行
    html = re.sub(r'\n\s*\n\s*\n', '\n\n', html)
    # 去除每行首尾空白
    lines = [line.strip() for line in html.split('\n')]
    return '\n'.join(line for line in lines if line)


def _fetch_url(url: str, max_length: int = 8000) -> dict:
    """抓取指定 URL 的网页内容并提取纯文本

    Args:
        url: 网页 URL
        max_length: 最大抓取字符数（默认 8000）

    Returns:
        网页内容字典
    """
    try:
        import requests
    except ImportError:
        return {"error": "缺少 requests 库，请安装: pip install requests"}

    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        }

        resp = requests.get(url, headers=headers, timeout=15)
        resp.raise_for_status()

        # 检测编码
        content_type = resp.headers.get("content-type", "")
        if "charset=" in content_type:
            encoding = content_type.split("charset=")[-1].split(";")[0].strip()
            resp.encoding = encoding
        else:
            resp.encoding = resp.apparent_encoding

        # 提取纯文本
        raw_text = resp.text
        clean_text = _strip_html(raw_text)
        clean_text = clean_text[:max_length]

        return {
            "url": url,
            "title": _extract_title(raw_text),
            "status_code": resp.status_code,
            "content": clean_text,
            "content_length": len(clean_text),
        }

    except Exception as e:
        return {"error": f"抓取页面失败: {e}", "url": url}


def _extract_title(html: str) -> str:
    """从 HTML 中提取标题"""
    m = re.search(r'<title[^>]*>(.*?)</title>', html, re.DOTALL | re.IGNORECASE)
    if m:
        return m.group(1).strip()
    return ""


web_fetch_tool = {
    "name": "fetch_webpage",
    "desc": "网页内容抓取",
    "schema": {
        "type": "function",
        "function": {
            "name": "fetch_webpage",
            "description": "获取指定 URL 的网页内容。适用于阅读文档、查看文章等场景。",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "要抓取的网页 URL（必须以 http:// 或 https:// 开头）",
                    },
                    "max_length": {
                        "type": "integer",
                        "description": "最大抓取的字符数（默认 5000）",
                        "default": 5000,
                    },
                },
                "required": ["url"],
            },
        },
    },
    "fn": lambda url, max_length=5000: _fetch_url(url, max_length),
}
