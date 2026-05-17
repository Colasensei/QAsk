"""文件读取工具 - 只读模式"""

import os
from typing import Any


def _read_file(path: str, max_length: int = 10000) -> dict:
    """读取本地文件内容（只读）

    Args:
        path: 文件路径（相对或绝对路径）
        max_length: 最大读取字符数（默认 10000）

    Returns:
        文件内容字典
    """
    try:
        # 解析路径
        path = os.path.expanduser(path)
        path = os.path.abspath(path)

        # 安全检查：不允许读取 .qask 目录下的敏感文件
        qask_dir = os.path.expanduser("~/.qask")
        if path.startswith(qask_dir):
            return {"error": "不允许读取 ~/.qask 目录下的敏感文件"}

        if not os.path.exists(path):
            return {"error": f"文件不存在: {path}"}

        if not os.path.isfile(path):
            return {"error": f"路径不是文件: {path}"}

        # 检查文件大小（避免读取超大文件）
        size = os.path.getsize(path)
        if size > max_length * 4:  # 粗略限制
            return {"error": f"文件过大 ({size} 字节)，最大支持 {max_length * 4} 字节"}

        # 尝试检测编码
        encodings = ["utf-8", "gbk", "gb2312", "latin-1"]
        content = None
        used_encoding = None

        for enc in encodings:
            try:
                with open(path, "r", encoding=enc) as f:
                    content = f.read(max_length)
                used_encoding = enc
                break
            except (UnicodeDecodeError, UnicodeError):
                continue

        if content is None:
            return {"error": "无法解码文件内容，文件可能是二进制格式"}

        return {
            "path": path,
            "filename": os.path.basename(path),
            "encoding": used_encoding,
            "content": content[:max_length],
            "content_length": min(len(content), max_length),
            "truncated": len(content) > max_length,
        }

    except Exception as e:
        return {"error": f"读取文件失败: {e}"}


file_read_tool = {
    "name": "read_file",
    "desc": "读取文件内容（只读）",
    "schema": {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "读取本地文件的内容。只能读取文本文件（自动检测编码），不能写入或修改文件。",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "文件路径，支持 ~ 开头的路径",
                    },
                    "max_length": {
                        "type": "integer",
                        "description": "最大读取的字符数（默认 10000）",
                        "default": 10000,
                    },
                },
                "required": ["path"],
            },
        },
    },
    "fn": lambda path, max_length=10000: _read_file(path, max_length),
}
