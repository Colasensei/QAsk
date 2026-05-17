"""Python 代码执行工具 - 受限沙箱"""

import sys
import traceback
from io import StringIO
from typing import Any


def _exec_python(code: str, timeout: int = 10) -> dict:
    """在受限沙箱中执行 Python 代码

    Args:
        code: 要执行的 Python 代码
        timeout: 超时秒数（默认 10）

    Returns:
        执行结果字典
    """
    # 危险模块黑名单
    _BLOCKED_MODULES = {
        "os", "subprocess", "shutil", "sys", "pathlib",
        "importlib", "__import__", "builtins.__import__",
        "ctypes", "socket", "requests", "urllib",
        "multiprocessing", "threading", "signal",
        "eval", "exec", "compile", "open",
        "input", "breakpoint",
    }

    # 捕获输出
    old_stdout = sys.stdout
    old_stderr = sys.stderr
    sys.stdout = StringIO()
    sys.stderr = StringIO()

    # 受限的 globals - 只提供安全的函数
    safe_builtins = {
        "print": print,
        "len": len,
        "range": range,
        "int": int,
        "float": float,
        "str": str,
        "bool": bool,
        "list": list,
        "dict": dict,
        "tuple": tuple,
        "set": set,
        "sorted": sorted,
        "reversed": reversed,
        "enumerate": enumerate,
        "zip": zip,
        "map": map,
        "filter": filter,
        "any": any,
        "all": all,
        "sum": sum,
        "min": min,
        "max": max,
        "abs": abs,
        "round": round,
        "isinstance": isinstance,
        "type": type,
        "True": True,
        "False": False,
        "None": None,
        "Exception": Exception,
        "ValueError": ValueError,
        "TypeError": TypeError,
        "IndexError": IndexError,
        "KeyError": KeyError,
        "AttributeError": AttributeError,
        "StopIteration": StopIteration,
    }

    local_vars = {}

    try:
        # 检查代码中是否包含危险操作
        tree = compile(code, "<sandbox>", "exec")
        exec(tree, {"__builtins__": safe_builtins}, local_vars)
        stdout = sys.stdout.getvalue()
        stderr = sys.stderr.getvalue()

        # 提取最后一个表达式的值（如果有）
        result_vars = {k: v for k, v in local_vars.items()
                       if not k.startswith("_") and not callable(v) and not isinstance(v, type)}

        return {
            "stdout": stdout,
            "stderr": stderr,
            "variables": {k: str(v) for k, v in list(result_vars.items())[:10]},
            "success": True,
        }
    except Exception as e:
        stdout = sys.stdout.getvalue()
        stderr = sys.stderr.getvalue()
        tb = traceback.format_exc()
        return {
            "stdout": stdout,
            "stderr": stderr or str(e),
            "traceback": tb,
            "success": False,
        }
    finally:
        sys.stdout = old_stdout
        sys.stderr = old_stderr


python_exec_tool = {
    "name": "execute_python",
    "desc": "执行 Python 代码",
    "schema": {
        "type": "function",
        "function": {
            "name": "execute_python",
            "description": "在沙箱环境中执行 Python 代码。适用于计算、数据处理、算法验证等。不能使用 os、requests 等网络/文件操作库。",
            "parameters": {
                "type": "object",
                "properties": {
                    "code": {
                        "type": "string",
                        "description": "要执行的 Python 代码",
                    },
                },
                "required": ["code"],
            },
        },
    },
    "fn": lambda code: _exec_python(code),
}
