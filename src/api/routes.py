"""
API 路由定义
"""

import logging
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ..agent import ChatAgent, TaskAgent
from ..agent.agent import ChatAgentConfig, TaskAgentConfig
from ..memory import ConversationMemory, TaskMemory
from ..tools import CalculatorTool, FileOperationsTool, WebSearchTool

logger = logging.getLogger(__name__)

# 创建路由器
chat_router = APIRouter()
task_router = APIRouter()
tool_router = APIRouter()

# 全局实例（实际项目中应该使用依赖注入）
chat_agent = None
task_agent = None
conversation_memory = ConversationMemory()
task_memory = TaskMemory()

# 请求/响应模型
class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None
    system_prompt: str | None = None

class ChatResponse(BaseModel):
    response: str
    session_id: str
    conversation_summary: str | None = None

class TaskRequest(BaseModel):
    description: str
    task_type: str | None = "general"

class TaskResponse(BaseModel):
    task_id: str
    status: str
    result: Any
    thought: str

class ToolRequest(BaseModel):
    tool_name: str
    input_data: dict[str, Any]

class ToolResponse(BaseModel):
    success: bool
    result: Any
    error: str | None = None

# 依赖函数
def get_chat_agent():
    global chat_agent
    if chat_agent is None:
        config = ChatAgentConfig(
            name="chat_agent",
            description="聊天型AI助手",
            model="gpt-4",
            temperature=0.7
        )
        chat_agent = ChatAgent(config)

        # 添加工具
        chat_agent.add_tool(WebSearchTool())
        chat_agent.add_tool(CalculatorTool())
        chat_agent.add_tool(FileOperationsTool())

    return chat_agent

def get_task_agent():
    global task_agent
    if task_agent is None:
        config = TaskAgentConfig(
            name="task_agent",
            description="任务执行AI助手",
            model="gpt-4",
            temperature=0.3
        )
        task_agent = TaskAgent(config)

        # 添加工具
        task_agent.add_tool(WebSearchTool())
        task_agent.add_tool(CalculatorTool())
        task_agent.add_tool(FileOperationsTool())

    return task_agent

# 聊天路由
@chat_router.post("/send", response_model=ChatResponse)
async def send_message(
    request: ChatRequest,
    agent: ChatAgent = Depends(get_chat_agent)
):
    """发送聊天消息"""
    try:
        # 设置会话
        if request.session_id:
            conversation_memory.start_session(request.session_id)

        # 处理消息
        response = await agent.process(request.message)

        # 获取会话摘要
        session_id = request.session_id or "default"
        summary = conversation_memory.get_conversation_summary(session_id)

        return ChatResponse(
            response=response,
            session_id=session_id,
            conversation_summary=summary
        )

    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@chat_router.get("/sessions")
async def get_sessions():
    """获取所有会话"""
    try:
        sessions = conversation_memory.get_active_sessions()
        session_stats = []

        for session_id in sessions:
            stats = conversation_memory.get_session_stats(session_id)
            session_stats.append(stats)

        return {
            "sessions": session_stats,
            "total_sessions": len(sessions)
        }

    except Exception as e:
        logger.error(f"Get sessions error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@chat_router.delete("/sessions/{session_id}")
async def clear_session(session_id: str):
    """清空特定会话"""
    try:
        await conversation_memory.clear_session(session_id)
        return {"message": f"Session {session_id} cleared"}

    except Exception as e:
        logger.error(f"Clear session error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# 任务路由
@task_router.post("/execute", response_model=TaskResponse)
async def execute_task(
    request: TaskRequest,
    agent: TaskAgent = Depends(get_task_agent)
):
    """执行任务"""
    try:
        # 处理任务
        result = await agent.process(request.description)

        # 生成任务ID
        import time
        task_id = f"task_{int(time.time())}"

        return TaskResponse(
            task_id=task_id,
            status="completed",
            result=result,
            thought=result.get("thought", "")
        )

    except Exception as e:
        logger.error(f"Task execution error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@task_router.get("/status/{task_id}")
async def get_task_status(task_id: str):
    """获取任务状态"""
    try:
        stats = task_memory.get_task_stats(task_id)
        if "error" in stats:
            raise HTTPException(status_code=404, detail="Task not found")

        return stats

    except Exception as e:
        logger.error(f"Get task status error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@task_router.get("/list")
async def list_tasks():
    """列出所有任务"""
    try:
        tasks = task_memory.get_active_tasks()
        task_list = []

        for task_id in tasks:
            stats = task_memory.get_task_stats(task_id)
            task_list.append(stats)

        return {
            "tasks": task_list,
            "total_tasks": len(tasks)
        }

    except Exception as e:
        logger.error(f"List tasks error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# 工具路由
@tool_router.post("/execute", response_model=ToolResponse)
async def execute_tool(request: ToolRequest):
    """执行工具"""
    try:
        # 获取工具实例
        tools = {
            "web_search": WebSearchTool(),
            "calculator": CalculatorTool(),
            "file_operations": FileOperationsTool()
        }

        if request.tool_name not in tools:
            raise HTTPException(status_code=400, detail=f"Tool {request.tool_name} not found")

        tool = tools[request.tool_name]

        # 执行工具
        result = await tool.run(request.input_data)

        return ToolResponse(
            success=result.success,
            result=result.result,
            error=result.error
        )

    except Exception as e:
        logger.error(f"Tool execution error: {e}")
        return ToolResponse(
            success=False,
            error=str(e)
        )

@tool_router.get("/list")
async def list_tools():
    """列出所有可用工具"""
    try:
        tools = [
            {
                "name": "web_search",
                "description": "网络搜索工具",
                "input_schema": WebSearchTool().get_schema()
            },
            {
                "name": "calculator",
                "description": "计算器工具",
                "input_schema": CalculatorTool().get_schema()
            },
            {
                "name": "file_operations",
                "description": "文件操作工具",
                "input_schema": FileOperationsTool().get_schema()
            }
        ]

        return {
            "tools": tools,
            "total_tools": len(tools)
        }

    except Exception as e:
        logger.error(f"List tools error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@tool_router.get("/{tool_name}/schema")
async def get_tool_schema(tool_name: str):
    """获取工具模式"""
    try:
        tools = {
            "web_search": WebSearchTool(),
            "calculator": CalculatorTool(),
            "file_operations": FileOperationsTool()
        }

        if tool_name not in tools:
            raise HTTPException(status_code=404, detail=f"Tool {tool_name} not found")

        tool = tools[tool_name]
        return tool.get_schema()

    except Exception as e:
        logger.error(f"Get tool schema error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
