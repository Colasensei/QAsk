"""工具注册中心 - Function Calling 支持

每个工具包含:
  name:     工具名称（AI 调用时使用）
  schema:   JSON Schema 定义（传递给 API）
  fn:       执行函数
  desc:     描述（给开发者看）
"""

from datetime import datetime
from typing import Any

from . import date_time, bing_search, baidu_search, calculator, python_exec, web_fetch, file_read, list_directory

# 工具注册表: name -> {"schema": ..., "fn": ...}
_TOOL_REGISTRY: dict[str, dict] = {}


def _register(tool_module):
    """注册一个工具模块"""
    for key in dir(tool_module):
        item = getattr(tool_module, key)
        if isinstance(item, dict) and "name" in item and "schema" in item and "fn" in item:
            _TOOL_REGISTRY[item["name"]] = item


# 自动注册所有工具模块
for mod in [date_time, bing_search, baidu_search, calculator, python_exec, web_fetch, file_read, list_directory]:
    _register(mod)


def get_schemas() -> list[dict]:
    """获取所有工具的 JSON Schema 列表（发送给 LLM API）"""
    return [t["schema"] for t in _TOOL_REGISTRY.values()]


def execute(name: str, args: dict[str, Any]) -> Any:
    """执行指定工具，返回结果"""
    tool = _TOOL_REGISTRY.get(name)
    if not tool:
        raise ValueError(f"未知工具: {name}")
    return tool["fn"](**args)


def get_tool_names() -> list[str]:
    """获取所有已注册的工具名称"""
    return list(_TOOL_REGISTRY.keys())
