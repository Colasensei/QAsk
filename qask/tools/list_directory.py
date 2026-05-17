"""目录列表工具 — 列出目录中的文件和子目录"""

import os
import stat
from typing import Any
from datetime import datetime


def _list_directory(path: str, max_items: int = 50) -> dict:
    """列出指定目录的内容

    Args:
        path: 目录路径
        max_items: 最多返回条目数（默认 50）

    Returns:
        目录内容和统计信息
    """
    try:
        path = os.path.expanduser(path)
        path = os.path.abspath(path)

        # 安全检查
        qask_dir = os.path.expanduser("~/.qask")
        if path.startswith(qask_dir):
            return {"error": "不允许列出 ~/.qask 目录下的内容"}

        if not os.path.exists(path):
            return {"error": f"路径不存在: {path}"}

        if not os.path.isdir(path):
            return {"error": f"路径不是目录: {path}"}

        # 收集目录项
        entries = []
        total_files = 0
        total_dirs = 0

        try:
            names = os.listdir(path)
        except PermissionError:
            return {"error": f"没有权限访问目录: {path}"}

        # 排序：目录在前，文件在后，按名称字母序
        items = []
        for name in names:
            if name.startswith("."):
                continue  # 跳过隐藏文件/目录
            full_path = os.path.join(path, name)
            try:
                is_dir = os.path.isdir(full_path)
                size = os.path.getsize(full_path) if not is_dir else 0
                mtime = os.path.getmtime(full_path)
                size_str = _format_size(size)
                items.append({
                    "name": name,
                    "type": "directory" if is_dir else "file",
                    "size": size_str,
                    "modified": datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M"),
                })
                if is_dir:
                    total_dirs += 1
                else:
                    total_files += 1
            except (OSError, PermissionError):
                continue

        # 排序：目录在前
        items.sort(key=lambda x: (0 if x["type"] == "directory" else 1, x["name"].lower()))

        truncated = len(items) > max_items
        entries = items[:max_items]

        return {
            "path": path,
            "name": os.path.basename(path) or path,
            "total_dirs": total_dirs,
            "total_files": total_files,
            "entries": entries,
            "entries_count": len(entries),
            "truncated": truncated,
        }

    except Exception as e:
        return {"error": f"列出目录失败: {e}"}


def _format_size(size_bytes: int) -> str:
    """将字节数转为可读格式"""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 ** 3:
        return f"{size_bytes / 1024 ** 2:.1f} MB"
    else:
        return f"{size_bytes / 1024 ** 3:.2f} GB"


list_directory_tool = {
    "name": "list_directory",
    "desc": "列出目录内容",
    "schema": {
        "type": "function",
        "function": {
            "name": "list_directory",
            "description": "列出指定目录中的文件和子目录（不包括隐藏文件和隐藏目录）。返回每个条目的名称、类型（文件/目录）、大小和修改时间。",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "目录路径，支持 ~ 开头的路径",
                    },
                    "max_items": {
                        "type": "integer",
                        "description": "最多返回的条目数（默认 50）",
                        "default": 50,
                    },
                },
                "required": ["path"],
            },
        },
    },
    "fn": lambda path, max_items=50: _list_directory(path, max_items),
}
