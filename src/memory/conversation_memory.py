"""
对话记忆实现
"""

import logging
from typing import Any

from .base import BaseMemory, MemoryItem

logger = logging.getLogger(__name__)


class ConversationMemory(BaseMemory):
    """对话记忆"""

    def __init__(self, max_items: int = 100):
        super().__init__(max_items)
        self.conversation_sessions: dict[str, list[MemoryItem]] = {}
        self.current_session_id: str | None = None

    async def add(self, content: Any, metadata: dict[str, Any] | None = None) -> None:
        """添加对话记忆"""
        if metadata is None:
            metadata = {}

        # 确保有会话ID
        if "session_id" not in metadata:
            if self.current_session_id:
                metadata["session_id"] = self.current_session_id
            else:
                metadata["session_id"] = "default"

        session_id = metadata["session_id"]

        # 添加到主记忆
        self._add_item(content, metadata)

        # 添加到会话记忆
        if session_id not in self.conversation_sessions:
            self.conversation_sessions[session_id] = []

        self.conversation_sessions[session_id].append(
            MemoryItem(
                content=content,
                timestamp=metadata.get("timestamp", self.items[-1].timestamp),
                metadata=metadata
            )
        )

        # 限制会话记忆大小
        if len(self.conversation_sessions[session_id]) > self.max_items:
            self.conversation_sessions[session_id] = self.conversation_sessions[session_id][-self.max_items:]

    async def retrieve(self, query: Any, limit: int | None = None) -> list[MemoryItem]:
        """检索对话记忆"""
        if isinstance(query, str) and query.startswith("session:"):
            # 按会话检索
            session_id = query.split(":", 1)[1]
            return await self.get_session_memory(session_id, limit)
        else:
            # 通用检索
            return self._search_items(str(query), limit)

    async def get_session_memory(self, session_id: str, limit: int | None = None) -> list[MemoryItem]:
        """获取特定会话的记忆"""
        if session_id not in self.conversation_sessions:
            return []

        items = self.conversation_sessions[session_id].copy()
        items.reverse()  # 最新的在前面

        if limit:
            items = items[:limit]

        return items

    async def clear(self) -> None:
        """清空所有记忆"""
        self.items.clear()
        self.conversation_sessions.clear()
        self.current_session_id = None
        self.logger.info("All conversation memory cleared")

    async def clear_session(self, session_id: str) -> None:
        """清空特定会话的记忆"""
        if session_id in self.conversation_sessions:
            del self.conversation_sessions[session_id]
            self.logger.info(f"Session memory cleared: {session_id}")

    def start_session(self, session_id: str) -> None:
        """开始新会话"""
        self.current_session_id = session_id
        if session_id not in self.conversation_sessions:
            self.conversation_sessions[session_id] = []
        self.logger.info(f"Started new conversation session: {session_id}")

    def end_session(self) -> None:
        """结束当前会话"""
        if self.current_session_id:
            self.logger.info(f"Ended conversation session: {self.current_session_id}")
            self.current_session_id = None

    def get_active_sessions(self) -> list[str]:
        """获取活跃会话列表"""
        return list(self.conversation_sessions.keys())

    def get_session_stats(self, session_id: str) -> dict[str, Any]:
        """获取会话统计信息"""
        if session_id not in self.conversation_sessions:
            return {"error": "Session not found"}

        items = self.conversation_sessions[session_id]
        return {
            "session_id": session_id,
            "total_messages": len(items),
            "first_message": items[0].timestamp if items else None,
            "last_message": items[-1].timestamp if items else None,
            "duration": items[-1].timestamp - items[0].timestamp if len(items) > 1 else 0
        }

    def get_conversation_summary(self, session_id: str, limit: int = 10) -> str:
        """获取对话摘要"""
        if session_id not in self.conversation_sessions:
            return "会话不存在"

        items = self.conversation_sessions[session_id][-limit:]

        if not items:
            return "会话为空"

        summary_parts = [f"会话 {session_id} 摘要:"]
        summary_parts.append(f"总消息数: {len(self.conversation_sessions[session_id])}")
        summary_parts.append(f"最近 {len(items)} 条消息:")

        for i, item in enumerate(items, 1):
            content_preview = str(item.content)[:50] + "..." if len(str(item.content)) > 50 else str(item.content)
            summary_parts.append(f"{i}. {content_preview}")

        return "\n".join(summary_parts)
