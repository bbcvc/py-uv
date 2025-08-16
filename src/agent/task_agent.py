"""
任务型AI Agent实现
"""

import logging
from typing import Any

from ..llm.openai_client import OpenAIClient
from .base import AgentConfig, BaseAgent

logger = logging.getLogger(__name__)


class TaskAgentConfig(AgentConfig):
    """任务Agent配置"""
    max_iterations: int = 5
    task_timeout: int = 300
    auto_retry: bool = True
    max_retries: int = 3


class TaskAgent(BaseAgent):
    """任务型AI Agent"""

    def __init__(self, config: TaskAgentConfig):
        super().__init__(config)
        self.config = config
        self.llm_client = OpenAIClient()

    async def process(self, task_description: str) -> dict[str, Any]:
        """处理任务"""
        return await self.run(task_description)

    async def think(self, context: str) -> str:
        """思考过程 - 分析任务和制定计划"""
        analysis_prompt = f"""
        分析以下任务并制定执行计划：
        
        任务描述：{context}
        
        请分析任务目标、执行步骤和可能的挑战。
        """

        analysis = await self.llm_client.generate(
            prompt=analysis_prompt,
            max_tokens=300,
            temperature=0.3
        )

        return analysis

    async def act(self, thought: str) -> Any:
        """执行行动 - 执行任务计划"""
        execution_prompt = f"""
        基于以下分析，执行任务：
        
        {thought}
        
        请提供具体的执行结果。
        """

        result = await self.llm_client.generate(
            prompt=execution_prompt,
            max_tokens=400,
            temperature=0.2
        )

        return {
            "status": "completed",
            "result": result,
            "thought": thought
        }
