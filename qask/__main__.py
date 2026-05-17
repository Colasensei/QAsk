"""QAsk 主入口

支持三种模式:
  ask       - 单次问答（默认）
  talk      - 交互对话模式
  talk-last - 延续上次对话
"""

import sys

from . import cli, config, history, llm, formatting


def _handle_ask(model: str, question: str,
                 api_key: str, api_url: str) -> None:
    """单次问答模式"""
    session_id = history.new_session()
    history.add_message(session_id, "user", question)

    messages = [{"role": "user", "content": question}]

    formatting.console.print()
    full_response = formatting.stream_with_markdown(
        llm.ask_stream(model, messages, api_key=api_key, api_url=api_url)
    )
    formatting.console.print()

    history.add_message(session_id, "assistant", full_response)


def _run_repl(session_id: str, model: str,
              api_key: str, api_url: str,
              existing_messages: list | None = None) -> None:
    """交互式 REPL 循环（用于 talk / talk-last）"""
    messages = list(existing_messages) if existing_messages else []

    formatting.console.print("[bold cyan]进入对话模式。输入 [yellow]exit[/yellow] 或 [yellow]quit[/yellow] 退出，Ctrl+C 也可退出。[/bold cyan]\n")

    while True:
        try:
            user_input = formatting.console.input("[bold green]>>>[/bold green] ")
        except KeyboardInterrupt:
            formatting.console.print("\n[yellow]退出对话模式。[/yellow]")
            break

        user_input = user_input.strip()
        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit"):
            formatting.console.print("[yellow]退出对话模式。[/yellow]")
            break

        messages.append({"role": "user", "content": user_input})
        history.add_message(session_id, "user", user_input)

        full_response = formatting.stream_with_markdown(
            llm.ask_stream(model, messages, api_key=api_key, api_url=api_url)
        )
        formatting.console.print()

        messages.append({"role": "assistant", "content": full_response})
        history.add_message(session_id, "assistant", full_response)


def _handle_config(args: dict) -> None:
    """处理 config 子命令"""
    cfg = config.load_config()
    action = args.get("config_action")

    if action is None:
        # 显示当前配置
        key = cfg.get('api_key', '')
        masked = key[:8] + '...' + key[-4:] if len(key) > 12 else '未设置'
        bing = cfg.get('bing_api_key', '')
        bing_masked = bing[:8] + '...' + bing[-4:] if len(bing) > 12 else '未设置'
        baidu = cfg.get('baidu_api_key', '')
        baidu_masked = baidu[:8] + '...' + baidu[-4:] if len(baidu) > 12 else '未设置'
        formatting.console.print("[bold cyan]当前配置:[/bold cyan]")
        formatting.console.print(f"  [dim]配置文件:[/dim] {config.CONFIG_PATH}")
        formatting.console.print(f"  [dim]模型名称:[/dim] {cfg.get('model_name', '未设置')}")
        formatting.console.print(f"  [dim]API 地址:[/dim] {cfg.get('api_url', '未设置')}")
        formatting.console.print(f"  [dim]API 密钥:[/dim] {masked}")
        formatting.console.print(f"  [dim]必应密钥:[/dim] {bing_masked}")
    elif action == "set":
        key = args.get("config_key")
        value = args.get("config_value")
        if not key or value is None:
            formatting.print_error("用法: tellme config set <key> <value>")
            sys.exit(1)
        config.set_(key, value)
        display = value
        if key == "api_key" and len(value) > 12:
            display = value[:8] + "..." + value[-4:]
        formatting.console.print(f"[green]已设置[/green] [bold]{key}[/bold] = {display}")
    else:
        formatting.print_error(f"未知的 config 操作: {action}")
        sys.exit(1)


def main() -> None:
    args = cli.parse_args()
    cfg = config.load_config()

    model = args["model"] or cfg.get("model_name", "gpt-4o")
    api_key = cfg.get("api_key", "")
    api_url = cfg.get("api_url", "https://api.openai.com/v1")
    mode = args["mode"]

    if mode == "config":
        _handle_config(args)
    elif mode == "ask":
        _handle_ask(model, args["question"], api_key, api_url)
    elif mode == "talk":
        session_id = history.new_session()
        _run_repl(session_id, model, api_key, api_url)
    elif mode == "talk-last":
        last_session = history.get_last_session()
        if last_session is None:
            formatting.print_error("没有找到上次的对话记录。")
            sys.exit(1)
        session_id = last_session["id"]
        existing = last_session.get("messages", [])
        _run_repl(session_id, model, api_key, api_url,
                   existing_messages=existing)


if __name__ == "__main__":
    main()
