"""
聊天型AI Agent实现
"""

import logging

from ..llm.openai_client import OpenAIClient
from .base import AgentConfig, BaseAgent

logger = logging.getLogger(__name__)


class ChatAgentConfig(AgentConfig):
    """聊天Agent配置"""
    system_prompt: str = Field(
        default="你是一个有用的AI助手，能够帮助用户解决各种问题。",
        description="系统提示词"
    )
    conversation_history_limit: int = Field(
        default=10,
        description="对话历史记录限制"
    )


class ChatAgent(BaseAgent):
    """聊天型AI Agent"""

    def __init__(self, config: ChatAgentConfig):
        super().__init__(config)
        self.config = config
        self.llm_client = OpenAIClient()
        self.conversation_history: list[dict[str, str]] = []

    async def process(self, user_message: str) -> str:
        """处理用户消息"""
        # 添加用户消息到对话历史
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })

        # 限制对话历史长度
        if len(self.conversation_history) > self.config.conversation_history_limit * 2:
            self.conversation_history = self.conversation_history[-self.config.conversation_history_limit * 2:]

        # 运行Agent流程
        response = await self.run(user_message)

        # 添加AI回复到对话历史
        self.conversation_history.append({
            "role": "assistant",
            "content": response
        })

        return response

    async def think(self, context: str) -> str:
        """思考过程 - 分析用户输入和上下文"""
        # 构建完整的上下文
        full_context = self._build_full_context(context)

        # 使用LLM进行思考
        thought_prompt = f"""
        基于以下上下文，分析用户的需求和意图：
        
        {full_context}
        
        请分析用户想要什么，并制定回复策略。
        """

        thought = await self.llm_client.generate(
            prompt=thought_prompt,
            max_tokens=200,
            temperature=0.3
        )

        return thought

    async def act(self, thought: str) -> str:
        """执行行动 - 生成回复"""
        # 构建回复提示词
        response_prompt = f"""
        基于你的思考：{thought}
        
        对话历史：
        {self._format_conversation_history()}
        
        请生成一个自然、有帮助的回复。回复应该：
        1. 直接回应用户的问题
        2. 保持对话的连贯性
        3. 如果有可用的工具，考虑使用它们
        4. 保持友好和专业的语调
        """

        # 生成回复
        response = await self.llm_client.generate(
            prompt=response_prompt,
            max_tokens=self.config.max_tokens,
            temperature=self.config.temperature
        )

        return response

    def _build_full_context(self, context: str) -> str:
        """构建完整的上下文"""
        context_parts = [context]

        # 添加系统提示词
        context_parts.append(f"System: {self.config.system_prompt}")

        # 添加可用工具信息
        if self.tools:
            tool_descriptions = [f"- {tool.name}: {tool.description}" for tool in self.tools]
            context_parts.append("Available tools:\n" + "\n".join(tool_descriptions))

        return "\n\n".join(context_parts)

    def _format_conversation_history(self) -> str:
        """格式化对话历史"""
        if not self.conversation_history:
            return "无对话历史"

        formatted_history = []
        for msg in self.conversation_history[-6:]:  # 只显示最近6条消息
            role = "用户" if msg["role"] == "user" else "AI"
            formatted_history.append(f"{role}: {msg['content']}")

        return "\n".join(formatted_history)

    def reset_conversation(self) -> None:
        """重置对话历史"""
        self.conversation_history.clear()
        self.memory.clear()
        logger.info("Conversation and memory reset")

    def get_conversation_summary(self) -> str:
        """获取对话摘要"""
        if not self.conversation_history:
            return "无对话历史"

        summary_prompt = f"""
        请为以下对话生成一个简洁的摘要：
        
        {self._format_conversation_history()}
        
        摘要应该包含：
        1. 对话的主要话题
        2. 用户的主要需求
        3. 已解决的问题
        4. 待解决的问题
        """

        # 这里可以调用LLM生成摘要，暂时返回简单统计
        user_messages = len([msg for msg in self.conversation_history if msg["role"] == "user"])
        ai_messages = len([msg for msg in self.conversation_history if msg["role"] == "assistant"])

        return f"对话统计：用户消息 {user_messages} 条，AI回复 {ai_messages} 条"
