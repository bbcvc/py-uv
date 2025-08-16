"""
Agent 测试
"""


import pytest

from src.agent import ChatAgent, TaskAgent
from src.agent.agent import ChatAgentConfig, TaskAgentConfig


class TestChatAgent:
    """聊天Agent测试"""

    @pytest.fixture
    def chat_config(self):
        """聊天Agent配置"""
        return ChatAgentConfig(
            name="test_chat_agent",
            description="测试聊天Agent",
            model="gpt-4",
            temperature=0.7
        )

    @pytest.fixture
    def chat_agent(self, chat_config):
        """聊天Agent实例"""
        return ChatAgent(chat_config)

    @pytest.mark.asyncio
    async def test_chat_agent_initialization(self, chat_agent):
        """测试聊天Agent初始化"""
        assert chat_agent.config.name == "test_chat_agent"
        assert chat_agent.config.description == "测试聊天Agent"
        assert chat_agent.config.model == "gpt-4"
        assert chat_agent.config.temperature == 0.7

    @pytest.mark.asyncio
    async def test_chat_agent_memory(self, chat_agent):
        """测试聊天Agent记忆功能"""
        # 测试添加记忆
        chat_agent.add_to_memory({"test": "data"})
        assert len(chat_agent.memory) == 1

        # 测试获取记忆
        memory = chat_agent.get_memory()
        assert len(memory) == 1
        assert memory[0]["test"] == "data"

    @pytest.mark.asyncio
    async def test_chat_agent_tools(self, chat_agent):
        """测试聊天Agent工具功能"""
        # 测试添加工具
        mock_tool = type("MockTool", (), {"name": "test_tool"})()
        chat_agent.add_tool(mock_tool)

        tools = chat_agent.get_tools()
        assert len(tools) == 1
        assert tools[0].name == "test_tool"


class TestTaskAgent:
    """任务Agent测试"""

    @pytest.fixture
    def task_config(self):
        """任务Agent配置"""
        return TaskAgentConfig(
            name="test_task_agent",
            description="测试任务Agent",
            model="gpt-4",
            temperature=0.3
        )

    @pytest.fixture
    def task_agent(self, task_config):
        """任务Agent实例"""
        return TaskAgent(task_config)

    @pytest.mark.asyncio
    async def test_task_agent_initialization(self, task_agent):
        """测试任务Agent初始化"""
        assert task_agent.config.name == "test_task_agent"
        assert task_agent.config.description == "测试任务Agent"
        assert task_agent.config.model == "gpt-4"
        assert task_agent.config.temperature == 0.3

    @pytest.mark.asyncio
    async def test_task_agent_config(self, task_agent):
        """测试任务Agent配置"""
        assert task_agent.config.max_iterations == 5
        assert task_agent.config.task_timeout == 300
        assert task_agent.config.auto_retry is True
        assert task_agent.config.max_retries == 3


class TestBaseAgent:
    """基础Agent测试"""

    @pytest.fixture
    def base_config(self):
        """基础Agent配置"""
        return ChatAgentConfig(
            name="test_base_agent",
            description="测试基础Agent",
            model="gpt-4",
            temperature=0.5
        )

    def test_agent_config_validation(self, base_config):
        """测试Agent配置验证"""
        assert base_config.name == "test_base_agent"
        assert base_config.description == "测试基础Agent"
        assert base_config.model == "gpt-4"
        assert base_config.temperature == 0.5
        assert base_config.max_tokens == 1000
        assert base_config.memory_enabled is True
        assert base_config.tools_enabled is True


if __name__ == "__main__":
    pytest.main([__file__])
