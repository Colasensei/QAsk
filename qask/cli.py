"""命令行参数解析

支持语法:
  tellme <问题>
  tellme LLM:<provider> Mode:<model> <问题>
  tellme talk [LLM:<provider>] [Mode:<model>]
  tellme talk-last [LLM:<provider>] [Mode:<model>]
  tellme config [set <key> <value>]
"""

import sys

from rich.console import Console
from rich.table import Table

VERSION = "0.1.0"

_console = Console(stderr=True)


def print_usage() -> None:
    """打印使用帮助"""
    name = "tellme"
    _console.print(f"[bold cyan]QAsk v{VERSION}[/bold cyan] - 终端 AI 问答工具\n")

    _console.print("[bold]用法:[/bold]")
    _console.print(f"  {name} [green]<问题>[/green]")
    _console.print(f"  {name} [[dim]LLM:[/dim][yellow]<提供商>[/yellow]] [[dim]Mode:[/dim][yellow]<模型>[/yellow]] [green]<问题>[/green]")
    _console.print(f"  {name} [magenta]talk[/magenta] [[dim]LLM:[/dim][yellow]<提供商>[/yellow]] [[dim]Mode:[/dim][yellow]<模型>[/yellow]]")
    _console.print(f"  {name} [magenta]talk-last[/magenta] [[dim]LLM:[/dim][yellow]<提供商>[/yellow]] [[dim]Mode:[/dim][yellow]<模型>[/yellow]]")
    _console.print(f"  {name} [magenta]config[/magenta]                    [dim]查看当前配置[/dim]")
    _console.print(f"  {name} [magenta]config set[/magenta] [yellow]<key>[/yellow] [yellow]<value>[/yellow]  [dim]设置配置项[/dim]")

    _console.print("\n[bold]示例:[/bold]")
    _console.print(f"  {name} 中国的首都是什么？")
    _console.print(f"  {name} LLM:openai Mode:gpt-4o-mini 用Python写一个快排")
    _console.print(f"  {name} [magenta]talk[/magenta]")
    _console.print(f"  {name} [magenta]talk-last[/magenta]")
    _console.print(f"  {name} [magenta]config[/magenta]")
    _console.print(f"  {name} [magenta]config set[/magenta] default_model gpt-4o")


def parse_args(argv: list[str] | None = None) -> dict:
    """解析命令行参数

    Returns:
        dict: {
            "mode": "ask" | "talk" | "talk-last" | "config",
            "provider": str | None,
            "model": str | None,
            "question": str | None,
            "config_action": str | None,     # "show" | "set"
            "config_key": str | None,
            "config_value": str | None,
        }
    """
    if argv is None:
        argv = sys.argv[1:]

    result = {
        "mode": "ask",
        "provider": None,
        "model": None,
        "question": None,
        "config_action": None,
        "config_key": None,
        "config_value": None,
    }

    if not argv:
        result["mode"] = "talk"
        return result

    parts = []
    mode_set = False
    config_mode = False

    for i, arg in enumerate(argv):
        if arg in ("-h", "--help"):
            print_usage()
            sys.exit(0)
        elif arg in ("-V", "--version"):
            _console.print(f"[bold cyan]QAsk v{VERSION}[/bold cyan]")
            sys.exit(0)
        elif arg == "config" and not mode_set:
            result["mode"] = "config"
            config_mode = True
            mode_set = True
        elif config_mode:
            # 处理 config 子命令参数
            if result["config_action"] is None:
                result["config_action"] = arg
            elif result["config_key"] is None:
                result["config_key"] = arg
            elif result["config_value"] is None:
                result["config_value"] = arg
        elif arg.startswith("LLM:"):
            result["provider"] = arg[4:]
        elif arg.startswith("Mode:"):
            result["model"] = arg[5:]
        elif arg in ("talk", "talk-last") and not mode_set:
            result["mode"] = arg
            mode_set = True
        else:
            parts.append(arg)

    if result["mode"] == "ask":
        question = " ".join(parts).strip()
        if not question:
            print_usage()
            sys.exit(1)
        result["question"] = question

    return result
