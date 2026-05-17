"""OpenAI 兼容 API 交互 - 流式输出 + Function Calling"""

import json
import sys
from typing import Any, Generator

from rich.console import Console

from . import tools as tools_module

_console = Console(stderr=True)


def _get_client(api_key: str, api_url: str):
    """获取 OpenAI 客户端"""
    if not api_key:
        _console.print(
            "\n[bold red]错误:[/bold red] 未配置 API 密钥。\n"
            "请先设置:\n"
            "  [bold]tellme config set api_key sk-xxx[/bold]\n"
            "或在配置文件中直接填写。\n",
        )
        sys.exit(1)

    try:
        from openai import OpenAI
    except ImportError:
        _console.print(
            "\n[bold red]错误:[/bold red] 缺少 [bold]openai[/bold] 库。请先安装:\n"
            "  [bold]pip install openai[/bold]\n",
        )
        sys.exit(1)

    return OpenAI(api_key=api_key, base_url=api_url)


def ask_stream(model: str, messages: list, *,
               api_key: str, api_url: str,
               with_tools: bool = True) -> Generator[str | tuple, None, None]:
    """流式问答，自动处理 Function Calling 工具调用

    当 AI 决定调用工具时，自动执行工具并将结果送回 AI，
    最终只输出纯文本响应。

    Yields:
        str | ("tool_start", name, args) | ("tool_end", name, summary)
            - str: 文本片段（实时流式输出）
            - ("tool_start", name, args_dict): 开始调用工具
            - ("tool_end", name, result_summary): 工具执行完毕
    """
    client = _get_client(api_key, api_url)
    msgs = list(messages)
    tool_schemas = tools_module.get_schemas() if with_tools else None

    while True:
        try:
            response = client.chat.completions.create(
                model=model,
                messages=msgs,
                tools=tool_schemas,
                stream=True,
            )
        except Exception as e:
            _console.print(f"\n[bold red]API 调用出错:[/bold red] {e}")
            sys.exit(1)

        # 收集流式数据
        text_buffer = ""
        reasoning_buffer = ""
        tool_calls: dict[int, dict[str, Any]] = {}
        finish_reason = None

        for chunk in response:
            delta = chunk.choices[0].delta if chunk.choices else None
            if not delta:
                continue

            if delta.content:
                text_buffer += delta.content
                yield delta.content

            # DeepSeek 的 reasoning_content（思考链）
            rc = getattr(delta, "reasoning_content", None)
            if rc:
                reasoning_buffer += rc

            if delta.tool_calls:
                for tc in delta.tool_calls:
                    idx = tc.index
                    if idx not in tool_calls:
                        tool_calls[idx] = {"id": "", "name": "", "args": ""}
                    if tc.id:
                        tool_calls[idx]["id"] += tc.id
                    if tc.function:
                        if tc.function.name:
                            tool_calls[idx]["name"] += tc.function.name
                        if tc.function.arguments:
                            tool_calls[idx]["args"] += tc.function.arguments

            if chunk.choices and chunk.choices[0].finish_reason:
                finish_reason = chunk.choices[0].finish_reason

        # 确定是否触发了工具调用
        is_tool_call = finish_reason == "tool_calls" or bool(tool_calls)

        if not is_tool_call:
            break  # 正常文本响应，结束循环

        # --- 工具调用处理 ---
        # 构建 assistant 消息（包含 tool_calls + reasoning_content）
        assistant_msg: dict[str, Any] = {"role": "assistant", "content": text_buffer or None}
        if reasoning_buffer:
            assistant_msg["reasoning_content"] = reasoning_buffer
        tool_call_list = []
        for idx in sorted(tool_calls.keys()):
            tc = tool_calls[idx]
            tool_call_list.append({
                "id": tc["id"],
                "type": "function",
                "function": {"name": tc["name"], "arguments": tc["args"]},
            })
        assistant_msg["tool_calls"] = tool_call_list
        msgs.append(assistant_msg)

        # 依次执行每个工具
        for idx in sorted(tool_calls.keys()):
            tc = tool_calls[idx]
            name = tc["name"]
            try:
                args = json.loads(tc["args"]) if tc["args"] else {}
            except json.JSONDecodeError:
                args = {}

            yield ("tool_start", name, args)

            try:
                result = tools_module.execute(name, args)
                result_str = json.dumps(result, ensure_ascii=False)
            except Exception as e:
                result_str = json.dumps({"error": str(e)}, ensure_ascii=False)
                result = {"error": str(e)}

            # 构造 summary
            summary = _make_tool_summary(name, result)
            yield ("tool_end", name, summary)

            msgs.append({
                "role": "tool",
                "tool_call_id": tc["id"],
                "content": result_str,
            })

        # 继续循环 → 将工具结果送回 AI 获取最终文本


def _make_tool_summary(name: str, result: Any) -> str:
    """根据工具名称和结果，生成一句话摘要"""
    if isinstance(result, dict) and "error" in result:
        return f"[red]错误:[/red] {result['error']}"

    if name == "get_current_datetime":
        return f"[cyan]{result.get('date')} {result.get('time')} {result.get('weekday')}[/cyan]"
    elif name in ("web_search", "baidu_search"):
        items = result if isinstance(result, list) else []
        if items and "error" not in items[0]:
            return f"找到 [bold]{len(items)}[/bold] 条结果"
        return "搜索完成"
    elif name == "calculate":
        if "result" in result:
            return f"[yellow]{result['expression']} = {result['result']}[/yellow]"
        return "计算完成"
    elif name == "execute_python":
        if result.get("success"):
            out = result.get("stdout", "")[:80]
            return "执行成功" + (f" | {out}" if out else "")
        return "[red]执行出错[/red]"
    elif name == "fetch_webpage":
        if "content" in result:
            return f"已获取 {result.get('content_length', 0)} 字符"
        return "抓取完成"
    elif name == "list_directory":
        if "entries" in result:
            return f"[dim]{result.get('name')}[/dim] — {result.get('total_dirs')} 目录 / {result.get('total_files')} 文件"
        return "列出完成"
    elif name == "read_file":
        if "content" in result:
            return f"[dim]{result.get('filename')}[/dim] ({result.get('content_length', 0)} 字符)"
        return "读取完成"
    return "[green]完成[/green]"
