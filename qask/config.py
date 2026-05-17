"""配置文件管理 - ~/.qask/config.json"""

import json
import os

CONFIG_DIR = os.path.expanduser("~/.qask")
CONFIG_PATH = os.path.join(CONFIG_DIR, "config.json")

DEFAULT_CONFIG = {
    "api_key": "",
    "api_url": "https://api.openai.com/v1",
    "model_name": "gpt-4o",
    "bing_api_key": "",
    "baidu_api_key": "",
}


def _ensure_dir():
    """确保配置目录存在"""
    os.makedirs(CONFIG_DIR, exist_ok=True)


def load_config() -> dict:
    """加载配置，若文件不存在则创建默认配置"""
    _ensure_dir()
    if not os.path.exists(CONFIG_PATH):
        save_config(DEFAULT_CONFIG)
        return dict(DEFAULT_CONFIG)
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return dict(DEFAULT_CONFIG)


def save_config(config: dict) -> None:
    """保存配置到文件"""
    _ensure_dir()
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def get(key: str, default=None):
    """获取配置项"""
    return load_config().get(key, default)


def set_(key: str, value) -> None:
    """设置配置项并保存"""
    config = load_config()
    config[key] = value
    save_config(config)
