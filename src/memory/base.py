"""
记忆基类
"""

import logging
from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel

logger = logging.getLogger(__name__)


class MemoryItem(BaseModel):
    """记忆项"""
    content: Any
    timestamp: float
    metadata: dict[str, Any] = {}


class BaseMemory(ABC):
    """记忆基类"""

    def __init__(self, max_items: int = 1000):
        self.max_items = max_items
        self.items: list[MemoryItem] = []
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")

    @abstractmethod
    async def add(self, content: Any, metadata: dict[str, Any] | None = None) -> None:
        """添加记忆项"""

    @abstractmethod
    async def retrieve(self, query: Any, limit: int | None = None) -> list[MemoryItem]:
        """检索记忆项"""

    @abstractmethod
    async def clear(self) -> None:
        """清空记忆"""

    def get_stats(self) -> dict[str, Any]:
        """获取记忆统计信息"""
        return {
            "total_items": len(self.items),
            "max_items": self.max_items,
            "memory_usage": len(self.items) / self.max_items if self.max_items > 0 else 0
        }

    def _add_item(self, content: Any, metadata: dict[str, Any] | None = None) -> None:
        """内部添加记忆项"""
        import time

        item = MemoryItem(
            content=content,
            timestamp=time.time(),
            metadata=metadata or {}
        )

        self.items.append(item)

        # 限制记忆项数量
        if len(self.items) > self.max_items:
            self.items = self.items[-self.max_items:]
            self.logger.debug("Memory limit reached, removed oldest items")

        self.logger.debug(f"Added memory item: {type(content).__name__}")

    def _search_items(self, query: str, limit: int | None = None) -> list[MemoryItem]:
        """搜索记忆项（简单实现）"""
        # 这里可以实现更复杂的搜索算法
        # 目前只是返回最近的记忆项
        items = self.items.copy()
        items.reverse()  # 最新的在前面

        if limit:
            items = items[:limit]

        return items
