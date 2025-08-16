"""
任务记忆实现
"""

import logging
from typing import Any

from .base import BaseMemory, MemoryItem

logger = logging.getLogger(__name__)


class TaskMemory(BaseMemory):
    """任务记忆"""

    def __init__(self, max_items: int = 200):
        super().__init__(max_items)
        self.task_sessions: dict[str, list[MemoryItem]] = {}
        self.task_results: dict[str, Any] = {}
        self.task_metadata: dict[str, dict[str, Any]] = {}

    async def add(self, content: Any, metadata: dict[str, Any] | None = None) -> None:
        """添加任务记忆"""
        if metadata is None:
            metadata = {}

        # 确保有任务ID
        if "task_id" not in metadata:
            metadata["task_id"] = "unknown"

        task_id = metadata["task_id"]

        # 添加到主记忆
        self._add_item(content, metadata)

        # 添加到任务记忆
        if task_id not in self.task_sessions:
            self.task_sessions[task_id] = []

        self.task_sessions[task_id].append(
            MemoryItem(
                content=content,
                timestamp=metadata.get("timestamp", self.items[-1].timestamp),
                metadata=metadata
            )
        )

        # 限制任务记忆大小
        if len(self.task_sessions[task_id]) > self.max_items:
            self.task_sessions[task_id] = self.task_sessions[task_id][-self.max_items:]

    async def retrieve(self, query: Any, limit: int | None = None) -> list[MemoryItem]:
        """检索任务记忆"""
        if isinstance(query, str) and query.startswith("task:"):
            # 按任务检索
            task_id = query.split(":", 1)[1]
            return await self.get_task_memory(task_id, limit)
        else:
            # 通用检索
            return self._search_items(str(query), limit)

    async def get_task_memory(self, task_id: str, limit: int | None = None) -> list[MemoryItem]:
        """获取特定任务的记忆"""
        if task_id not in self.task_sessions:
            return []

        items = self.task_sessions[task_id].copy()
        items.reverse()  # 最新的在前面

        if limit:
            items = items[:limit]

        return items

    async def clear(self) -> None:
        """清空所有记忆"""
        self.items.clear()
        self.task_sessions.clear()
        self.task_results.clear()
        self.task_metadata.clear()
        self.logger.info("All task memory cleared")

    async def clear_task(self, task_id: str) -> None:
        """清空特定任务的记忆"""
        if task_id in self.task_sessions:
            del self.task_sessions[task_id]
        if task_id in self.task_results:
            del self.task_results[task_id]
        if task_id in self.task_metadata:
            del self.task_metadata[task_id]
        self.logger.info(f"Task memory cleared: {task_id}")

    def add_task_result(self, task_id: str, result: Any) -> None:
        """添加任务结果"""
        self.task_results[task_id] = result
        self.logger.debug(f"Added task result for {task_id}")

    def get_task_result(self, task_id: str) -> Any | None:
        """获取任务结果"""
        return self.task_results.get(task_id)

    def add_task_metadata(self, task_id: str, metadata: dict[str, Any]) -> None:
        """添加任务元数据"""
        if task_id not in self.task_metadata:
            self.task_metadata[task_id] = {}

        self.task_metadata[task_id].update(metadata)
        self.logger.debug(f"Updated task metadata for {task_id}")

    def get_task_metadata(self, task_id: str) -> dict[str, Any]:
        """获取任务元数据"""
        return self.task_metadata.get(task_id, {})

    def get_active_tasks(self) -> list[str]:
        """获取活跃任务列表"""
        return list(self.task_sessions.keys())

    def get_task_stats(self, task_id: str) -> dict[str, Any]:
        """获取任务统计信息"""
        if task_id not in self.task_sessions:
            return {"error": "Task not found"}

        items = self.task_sessions[task_id]
        metadata = self.task_metadata.get(task_id, {})

        return {
            "task_id": task_id,
            "total_steps": len(items),
            "first_step": items[0].timestamp if items else None,
            "last_step": items[-1].timestamp if items else None,
            "duration": items[-1].timestamp - items[0].timestamp if len(items) > 1 else 0,
            "status": metadata.get("status", "unknown"),
            "result": self.task_results.get(task_id),
            "metadata": metadata
        }

    def get_task_summary(self, task_id: str, limit: int = 10) -> str:
        """获取任务摘要"""
        if task_id not in self.task_sessions:
            return "任务不存在"

        items = self.task_sessions[task_id][-limit:]
        metadata = self.task_metadata.get(task_id, {})
        result = self.task_results.get(task_id)

        if not items:
            return "任务为空"

        summary_parts = [f"任务 {task_id} 摘要:"]
        summary_parts.append(f"状态: {metadata.get('status', 'unknown')}")
        summary_parts.append(f"总步骤数: {len(self.task_sessions[task_id])}")

        if result:
            summary_parts.append(f"结果: {result}")

        summary_parts.append(f"最近 {len(items)} 个步骤:")

        for i, item in enumerate(items, 1):
            content_preview = str(item.content)[:50] + "..." if len(str(item.content)) > 50 else str(item.content)
            step_type = item.metadata.get("step_type", "unknown")
            summary_parts.append(f"{i}. [{step_type}] {content_preview}")

        return "\n".join(summary_parts)

    def add_failure(self, step: dict[str, Any], error: str, iteration: int) -> None:
        """记录失败信息"""
        failure_data = {
            "step": step,
            "error": error,
            "iteration": iteration,
            "timestamp": self.items[-1].timestamp if self.items else None,
            "type": "failure"
        }

        # 添加到失败记忆
        self._add_item(failure_data, {"type": "failure"})

        # 如果有关联的任务ID，也添加到任务记忆
        if "task_id" in step:
            task_id = step["task_id"]
            if task_id not in self.task_sessions:
                self.task_sessions[task_id] = []

            self.task_sessions[task_id].append(
                MemoryItem(
                    content=failure_data,
                    timestamp=failure_data["timestamp"],
                    metadata={"type": "failure"}
                )
            )

        self.logger.warning(f"Task failure recorded: {error}")

    def get_failure_history(self, limit: int | None = None) -> list[MemoryItem]:
        """获取失败历史"""
        failure_items = [item for item in self.items if item.metadata.get("type") == "failure"]

        if limit:
            failure_items = failure_items[-limit:]

        return failure_items
