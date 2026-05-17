"""Markdown 格式化输出 - 使用 rich 库渲染彩色终端输出"""

from rich.console import Console
from rich.markdown import Markdown
from rich.live import Live
from rich.spinner import Spinner
from rich.panel import Panel
from rich.text import Text
from rich.table import Table

console = Console()


def stream_with_markdown(stream_generator) -> str:
    """流式接收 API 响应（含可能的工具调用），实时渲染

    可处理两种 yield 类型:
      - str: 文本片段，用 Markdown 渲染
      - ("tool_start", name, args): 工具开始执行
      - ("tool_end", name, summary): 工具执行完毕

    Returns:
        完整的响应文本
    """
    full_response = ""
    spinner = Spinner("dots", text="思考中...")

    try:
        with Live(
            spinner,
            console=console,
            refresh_per_second=16,
            transient=False,
        ) as live:
            for item in stream_generator:
                # 文本片段 — 始终通过 live 显示，自然替换工具信息
                if isinstance(item, str):
                    full_response += item
                    try:
                        md = Markdown(full_response, code_theme="monokai")
                        live.update(md)
                    except Exception:
                        live.update(full_response)

                # 工具开始
                elif isinstance(item, tuple) and item[0] == "tool_start":
                    _, name, args = item
                    args_str = json_preview(args)
                    live.update(
                        Panel(
                            f"[bold cyan]> {name}[/bold cyan]\n[dim]{args_str}[/dim]",
                            border_style="cyan",
                            padding=(0, 1),
                        )
                    )

                # 工具结束
                elif isinstance(item, tuple) and item[0] == "tool_end":
                    _, name, summary = item
                    summary_text = Text.from_markup(
                        f"[bold cyan]> {name}[/bold cyan] — {summary}"
                    )
                    live.update(summary_text)

    except KeyboardInterrupt:
        console.print("\n[yellow]已中断[/yellow]")
        return full_response

    return full_response


def json_preview(obj: dict, max_len: int = 80) -> str:
    """将字典转成适合预览的短字符串"""
    import json
    s = json.dumps(obj, ensure_ascii=False, indent=None, separators=(",", ": "))
    return s[:max_len] + "..." if len(s) > max_len else s


def print_markdown(text: str) -> None:
    """直接渲染一段 Markdown 文本（非流式）"""
    try:
        md = Markdown(text, code_theme="monokai")
        console.print(md)
    except Exception:
        console.print(text)


def print_divider(char: str = "─", style: str = "dim") -> None:
    """打印分隔线"""
    console.rule(style=style)


def print_error(message: str) -> None:
    """打印错误消息（红色）"""
    console.print(f"[bold red]错误:[/bold red] {message}")
