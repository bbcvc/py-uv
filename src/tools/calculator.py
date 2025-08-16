"""
计算器工具
"""

import ast
import logging
import operator

from pydantic import Field

from .base import BaseTool, ToolInput, ToolOutput

logger = logging.getLogger(__name__)


class CalculatorInput(ToolInput):
    """计算器输入"""
    expression: str = Field(..., description="数学表达式")


class CalculatorOutput(ToolOutput):
    """计算器输出"""
    result: int | float = Field(None, description="计算结果")
    expression: str = Field(None, description="原始表达式")


class CalculatorTool(BaseTool):
    """计算器工具"""

    def __init__(self):
        super().__init__()
        self.name = "CalculatorTool"
        self.description = "执行数学计算，支持基本运算和函数"
        self.input_model = CalculatorInput
        self.output_model = CalculatorOutput

        # 定义安全的操作符
        self.safe_operators = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.Pow: operator.pow,
            ast.USub: operator.neg,
            ast.UAdd: operator.pos,
        }

    async def execute(self, input_data: CalculatorInput) -> CalculatorOutput:
        """执行计算"""
        try:
            expression = input_data.expression.strip()

            # 验证表达式安全性
            if not self._is_safe_expression(expression):
                return CalculatorOutput(
                    success=False,
                    error="表达式包含不安全的操作"
                )

            # 计算结果
            result = self._evaluate_expression(expression)

            return CalculatorOutput(
                success=True,
                result=result,
                expression=expression
            )

        except Exception as e:
            logger.error(f"Calculation failed: {e}")
            return CalculatorOutput(
                success=False,
                error=str(e)
            )

    def _is_safe_expression(self, expression: str) -> bool:
        """检查表达式是否安全"""
        # 检查是否包含危险字符
        dangerous_chars = ["__", "import", "eval", "exec", "open", "file"]
        for char in dangerous_chars:
            if char in expression:
                return False

        # 检查是否只包含安全的字符
        safe_chars = set("0123456789+-*/.()^% ")
        return all(c in safe_chars for c in expression)

    def _evaluate_expression(self, expression: str) -> int | float:
        """计算表达式"""
        try:
            # 解析AST
            tree = ast.parse(expression, mode="eval")

            # 安全计算
            result = self._eval_node(tree.body)

            return result

        except Exception as e:
            raise ValueError(f"表达式计算失败: {e}")

    def _eval_node(self, node) -> int | float:
        """递归计算AST节点"""
        if isinstance(node, ast.Constant):
            return node.value

        elif isinstance(node, ast.BinOp):
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)

            if type(node.op) in self.safe_operators:
                return self.safe_operators[type(node.op)](left, right)
            else:
                raise ValueError(f"不支持的操作符: {type(node.op)}")

        elif isinstance(node, ast.UnaryOp):
            operand = self._eval_node(node.operand)

            if type(node.op) in self.safe_operators:
                return self.safe_operators[type(node.op)](operand)
            else:
                raise ValueError(f"不支持的一元操作符: {type(node.op)}")

        else:
            raise ValueError(f"不支持的节点类型: {type(node)}")

    def _simple_eval(self, expression: str) -> int | float:
        """简单表达式计算（备用方法）"""
        # 移除所有空格
        expression = expression.replace(" ", "")

        # 处理基本运算
        if "+" in expression:
            parts = expression.split("+")
            return sum(self._simple_eval(part) for part in parts)

        elif "-" in expression:
            parts = expression.split("-")
            if len(parts) == 2:
                return self._simple_eval(parts[0]) - self._simple_eval(parts[1])
            else:
                return -self._simple_eval(parts[1])

        elif "*" in expression:
            parts = expression.split("*")
            result = 1
            for part in parts:
                result *= self._simple_eval(part)
            return result

        elif "/" in expression:
            parts = expression.split("/")
            if len(parts) == 2:
                return self._simple_eval(parts[0]) / self._simple_eval(parts[1])
            else:
                raise ValueError("除法表达式格式错误")

        elif "^" in expression:
            parts = expression.split("^")
            if len(parts) == 2:
                return self._simple_eval(parts[0]) ** self._simple_eval(parts[1])
            else:
                raise ValueError("幂运算表达式格式错误")

        else:
            # 尝试转换为数字
            try:
                return float(expression)
            except ValueError:
                raise ValueError(f"无法解析表达式: {expression}")

    def get_supported_operations(self) -> dict[str, str]:
        """获取支持的操作"""
        return {
            "加法": "+",
            "减法": "-",
            "乘法": "*",
            "除法": "/",
            "幂运算": "^",
            "括号": "()",
            "负数": "-x"
        }

    def get_examples(self) -> list[dict[str, str]]:
        """获取使用示例"""
        return [
            {"expression": "2 + 3", "description": "基本加法"},
            {"expression": "10 - 5", "description": "基本减法"},
            {"expression": "4 * 6", "description": "基本乘法"},
            {"expression": "15 / 3", "description": "基本除法"},
            {"expression": "2^3", "description": "幂运算"},
            {"expression": "(2 + 3) * 4", "description": "带括号的表达式"},
            {"expression": "-5 + 3", "description": "负数运算"}
        ]
