"""数学表达式计算工具 - 安全沙箱执行"""

import ast
import math
import operator
from typing import Any

# 允许的运算符映射
_ALLOWED_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

# 允许的数学函数
_ALLOWED_FUNCS = {
    "abs": abs,
    "round": round,
    "min": min,
    "max": max,
    "sum": sum,
    "int": int,
    "float": float,
    "len": len,
}

# math 模块的常用函数
_ALLOWED_MATH = {
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "log": math.log,
    "log10": math.log10,
    "exp": math.exp,
    "pi": math.pi,
    "e": math.e,
    "ceil": math.ceil,
    "floor": math.floor,
    "factorial": math.factorial,
    "degrees": math.degrees,
    "radians": math.radians,
}


class _SafeEvaluator(ast.NodeVisitor):
    """安全表达式求值器 - 只允许数学运算和受限函数"""

    def __init__(self):
        self._names = {**_ALLOWED_FUNCS, **_ALLOWED_MATH}

    def visit_Expression(self, node):
        return self.visit(node.body)

    def visit_Constant(self, node):
        return node.value

    def visit_NamedExpr(self, node):
        raise ValueError("不支持赋值表达式 (:=)")

    def visit_List(self, node):
        return [self.visit(el) for el in node.elts]

    def visit_Tuple(self, node):
        return tuple(self.visit(el) for el in node.elts)

    def visit_UnaryOp(self, node):
        op = _ALLOWED_OPS.get(type(node.op))
        if op is None:
            raise ValueError(f"不支持的操作: {type(node.op).__name__}")
        return op(self.visit(node.operand))

    def visit_BinOp(self, node):
        op = _ALLOWED_OPS.get(type(node.op))
        if op is None:
            raise ValueError(f"不支持的操作: {type(node.op).__name__}")
        return op(self.visit(node.left), self.visit(node.right))

    def visit_BoolOp(self, node):
        values = [self.visit(v) for v in node.values]
        if isinstance(node.op, ast.And):
            return all(values)
        elif isinstance(node.op, ast.Or):
            return any(values)
        raise ValueError("不支持的操作")

    def visit_Compare(self, node):
        ops = {
            ast.Eq: operator.eq,
            ast.NotEq: operator.ne,
            ast.Lt: operator.lt,
            ast.LtE: operator.le,
            ast.Gt: operator.gt,
            ast.GtE: operator.ge,
        }
        left = self.visit(node.left)
        for op, right_node in zip(node.ops, node.comparators):
            op_func = ops.get(type(op))
            if op_func is None:
                raise ValueError(f"不支持的比较: {type(op).__name__}")
            right = self.visit(right_node)
            if not op_func(left, right):
                return False
            left = right
        return True

    def visit_Name(self, node):
        if node.id in self._names:
            return self._names[node.id]
        raise ValueError(f"不支持的变量/函数: {node.id}")

    def visit_Call(self, node):
        func_name = ""
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            func_name = f"{self.visit(node.func.value)}.{node.func.attr}"
        else:
            raise ValueError("不支持的函数调用")

        args = [self.visit(a) for a in node.args]

        if func_name in self._names:
            return self._names[func_name](*args)

        # 支持 math.xxx 形式
        if func_name.startswith("math."):
            name = func_name[5:]
            if name in _ALLOWED_MATH:
                return _ALLOWED_MATH[name](*args)

        raise ValueError(f"不支持的函数: {func_name}")

    def generic_visit(self, node):
        raise ValueError(f"不支持的语法: {type(node).__name__}")


def _calculate(expression: str) -> dict:
    """安全计算数学表达式

    Args:
        expression: 数学表达式字符串

    Returns:
        计算结果字典 {"result": ..., "error": ...}
    """
    expression = expression.strip()

    try:
        tree = ast.parse(expression, mode="eval")
        evaluator = _SafeEvaluator()
        result = evaluator.visit(tree)
        return {"result": result, "expression": expression}
    except ValueError as e:
        return {"error": str(e), "expression": expression}
    except SyntaxError:
        return {"error": "表达式语法错误", "expression": expression}
    except Exception as e:
        return {"error": f"计算错误: {e}", "expression": expression}


calculator_tool = {
    "name": "calculate",
    "desc": "数学表达式计算",
    "schema": {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "计算数学表达式，支持四则运算、幂、三角函数、对数、比较运算等。不支持变量赋值。",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "数学表达式，如 '2 + 2', 'sqrt(144)', 'sin(pi/2)', '3 ** 4', 'log(100, 10)'",
                    },
                },
                "required": ["expression"],
            },
        },
    },
    "fn": lambda expression: _calculate(expression),
}
