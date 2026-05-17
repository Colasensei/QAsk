"""会话历史管理 - ~/.qask/history.json

结构:
{
  "sessions": [
    {
      "id": "uuid",
      "messages": [
        {"role": "user", "content": "..."},
        {"role": "assistant", "content": "..."}
      ]
    }
  ]
}
"""

import json
import os
import uuid

HISTORY_DIR = os.path.expanduser("~/.qask")
HISTORY_PATH = os.path.join(HISTORY_DIR, "history.json")
MAX_ROUNDS = 50  # 最多保存 50 轮（一问一答算一轮）


def _ensure_dir():
    os.makedirs(HISTORY_DIR, exist_ok=True)


def _empty_history() -> dict:
    return {"sessions": []}


def load_history() -> dict:
    """加载历史文件，若不存在则返回空历史"""
    _ensure_dir()
    if not os.path.exists(HISTORY_PATH):
        return _empty_history()
    try:
        with open(HISTORY_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return _empty_history()


def save_history(history: dict) -> None:
    """保存历史到文件"""
    _ensure_dir()
    with open(HISTORY_PATH, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


def new_session() -> str:
    """创建新会话，返回 session_id"""
    history = load_history()
    session_id = str(uuid.uuid4())
    history["sessions"].append({"id": session_id, "messages": []})
    _truncate(history)
    save_history(history)
    return session_id


def get_last_session() -> dict | None:
    """获取最后一个会话（用于 talk-last）"""
    history = load_history()
    sessions = history.get("sessions", [])
    return sessions[-1] if sessions else None


def add_message(session_id: str, role: str, content: str) -> None:
    """向指定会话追加消息"""
    history = load_history()
    for session in history["sessions"]:
        if session["id"] == session_id:
            session["messages"].append({"role": role, "content": content})
            break
    save_history(history)


def get_messages(session_id: str) -> list:
    """获取指定会话的所有消息"""
    history = load_history()
    for session in history["sessions"]:
        if session["id"] == session_id:
            return session["messages"]
    return []


def _truncate(history: dict) -> None:
    """裁剪历史，只保留最近 MAX_ROUNDS 轮对话（一问一答一轮 = 2 条消息）"""
    sessions = history.get("sessions", [])
    total_messages = sum(len(s["messages"]) for s in sessions)
    # 如果总消息数超过限制，从最早的会话开始裁剪
    while total_messages > MAX_ROUNDS * 2 and sessions:
        oldest = sessions[0]
        msg_count = len(oldest["messages"])
        if total_messages - msg_count >= 0:
            sessions.pop(0)
            total_messages -= msg_count
        else:
            break
    history["sessions"] = sessions
