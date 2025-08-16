"""
工具基类
"""

import logging
from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class ToolInput(BaseModel):
    """工具输入基类"""


class ToolOutput(BaseModel):
    """工具输出基类"""
    success: bool = Field(..., description="是否成功")
    result: Any = Field(None, description="执行结果")
    error: str | None = Field(None, description="错误信息")


class BaseTool(ABC):
    """工具基类"""

    def __init__(self):
        self.name = self.__class__.__name__
        self.description = self.__doc__ or "工具描述"
        self.logger = logging.getLogger(f"{__name__}.{self.name}")

    @abstractmethod
    async def execute(self, input_data: ToolInput) -> ToolOutput:
        """执行工具"""

    def validate_input(self, input_data: ToolInput) -> bool:
        """验证输入"""
        try:
            # 这里可以添加输入验证逻辑
            return True
        except Exception as e:
            self.logger.error(f"Input validation failed: {e}")
            return False

    def get_schema(self) -> dict[str, Any]:
        """获取工具模式"""
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self._get_input_schema(),
            "output_schema": self._get_output_schema()
        }

    def _get_input_schema(self) -> dict[str, Any]:
        """获取输入模式"""
        if hasattr(self, "input_model"):
            return self.input_model.model_json_schema()
        return {}

    def _get_output_schema(self) -> dict[str, Any]:
        """获取输出模式"""
        if hasattr(self, "output_model"):
            return self.output_model.model_json_schema()
        return {}

    async def run(self, input_data: ToolInput) -> ToolOutput:
        """运行工具的主方法"""
        try:
            self.logger.info(f"Starting tool execution: {self.name}")

            # 验证输入
            if not self.validate_input(input_data):
                return ToolOutput(
                    success=False,
                    error="输入验证失败"
                )

            # 执行工具
            result = await self.execute(input_data)

            self.logger.info(f"Tool execution completed: {self.name}")
            return result

        except Exception as e:
            self.logger.error(f"Tool execution failed: {e}")
            return ToolOutput(
                success=False,
                error=str(e)
            )
