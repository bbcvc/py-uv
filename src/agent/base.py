"""
AI Agent 基础类
"""

import asyncio
import logging
from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class AgentConfig(BaseModel):
    """Agent 配置类"""
    name: str = Field(..., description="Agent名称")
    description: str = Field(..., description="Agent描述")
    model: str = Field(default="gpt-4", description="使用的AI模型")
    temperature: float = Field(default=0.7, description="模型温度参数")
    max_tokens: int = Field(default=1000, description="最大token数")
    memory_enabled: bool = Field(default=True, description="是否启用记忆功能")
    tools_enabled: bool = Field(default=True, description="是否启用工具功能")


class BaseAgent(ABC):
    """AI Agent 基础抽象类"""

    def __init__(self, config: AgentConfig):
        self.config = config
        self.memory: list[dict[str, Any]] = []
        self.tools: list[Any] = []
        self.logger = logging.getLogger(f"{__name__}.{config.name}")

    @abstractmethod
    async def process(self, input_data: Any) -> Any:
        """处理输入数据的主要方法"""

    @abstractmethod
    async def think(self, context: str) -> str:
        """思考过程"""

    @abstractmethod
    async def act(self, thought: str) -> Any:
        """执行行动"""

    def add_to_memory(self, item: dict[str, Any]) -> None:
        """添加记忆"""
        if self.config.memory_enabled:
            self.memory.append(item)
            self.logger.debug(f"Added to memory: {item}")

    def get_memory(self, limit: int | None = None) -> list[dict[str, Any]]:
        """获取记忆"""
        if not self.config.memory_enabled:
            return []

        if limit:
            return self.memory[-limit:]
        return self.memory.copy()

    def add_tool(self, tool: Any) -> None:
        """添加工具"""
        if self.config.tools_enabled:
            self.tools.append(tool)
            self.logger.debug(f"Added tool: {tool}")

    def get_tools(self) -> list[Any]:
        """获取工具列表"""
        return self.tools.copy()

    async def run(self, input_data: Any) -> Any:
        """运行Agent的完整流程"""
        try:
            self.logger.info(f"Starting processing for input: {input_data}")

            # 思考阶段
            context = self._build_context(input_data)
            thought = await self.think(context)

            # 行动阶段
            result = await self.act(thought)

            # 记录到记忆
            self.add_to_memory({
                "input": input_data,
                "thought": thought,
                "result": result,
                "timestamp": asyncio.get_event_loop().time()
            })

            self.logger.info("Processing completed successfully")
            return result

        except Exception as e:
            self.logger.error(f"Error during processing: {e}")
            raise

    def _build_context(self, input_data: Any) -> str:
        """构建上下文"""
        context_parts = [f"Input: {input_data}"]

        if self.config.memory_enabled and self.memory:
            recent_memory = self.get_memory(limit=5)
            context_parts.append(f"Recent memory: {recent_memory}")

        if self.config.tools_enabled and self.tools:
            context_parts.append(f"Available tools: {[tool.__class__.__name__ for tool in self.tools]}")

        return "\n".join(context_parts)
