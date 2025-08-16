"""
文件操作工具
"""

import logging
from pathlib import Path
from typing import Any

from pydantic import Field

from .base import BaseTool, ToolInput, ToolOutput

logger = logging.getLogger(__name__)


class FileReadInput(ToolInput):
    """文件读取输入"""
    file_path: str = Field(..., description="文件路径")
    encoding: str = Field(default="utf-8", description="文件编码")


class FileWriteInput(ToolInput):
    """文件写入输入"""
    file_path: str = Field(..., description="文件路径")
    content: str = Field(..., description="文件内容")
    encoding: str = Field(default="utf-8", description="文件编码")
    mode: str = Field(default="w", description="写入模式")


class FileListInput(ToolInput):
    """文件列表输入"""
    directory_path: str = Field(..., description="目录路径")
    pattern: str = Field(default="*", description="文件匹配模式")
    recursive: bool = Field(default=False, description="是否递归搜索")


class FileInfoInput(ToolInput):
    """文件信息输入"""
    file_path: str = Field(..., description="文件路径")


class FileReadOutput(ToolOutput):
    """文件读取输出"""
    result: str = Field(None, description="文件内容")
    file_path: str = Field(None, description="文件路径")
    file_size: int = Field(None, description="文件大小")


class FileWriteOutput(ToolOutput):
    """文件写入输出"""
    result: str = Field(None, description="写入结果")
    file_path: str = Field(None, description="文件路径")
    bytes_written: int = Field(None, description="写入字节数")


class FileListOutput(ToolOutput):
    """文件列表输出"""
    result: list[dict[str, Any]] = Field(default_factory=list, description="文件列表")
    directory_path: str = Field(None, description="目录路径")
    total_files: int = Field(None, description="文件总数")


class FileInfoOutput(ToolOutput):
    """文件信息输出"""
    result: dict[str, Any] = Field(None, description="文件信息")
    file_path: str = Field(None, description="文件路径")


class FileOperationsTool(BaseTool):
    """文件操作工具"""

    def __init__(self):
        super().__init__()
        self.name = "FileOperationsTool"
        self.description = "执行文件读写、列表和信息查询操作"
        self.input_model = None  # 动态确定
        self.output_model = None  # 动态确定

    async def execute(self, input_data: ToolInput) -> ToolOutput:
        """执行文件操作"""
        try:
            if isinstance(input_data, FileReadInput):
                return await self._read_file(input_data)
            elif isinstance(input_data, FileWriteInput):
                return await self._write_file(input_data)
            elif isinstance(input_data, FileListInput):
                return await self._list_files(input_data)
            elif isinstance(input_data, FileInfoInput):
                return await self._get_file_info(input_data)
            else:
                return ToolOutput(
                    success=False,
                    error="不支持的操作类型"
                )

        except Exception as e:
            logger.error(f"File operation failed: {e}")
            return ToolOutput(
                success=False,
                error=str(e)
            )

    async def _read_file(self, input_data: FileReadInput) -> FileReadOutput:
        """读取文件"""
        try:
            file_path = Path(input_data.file_path)

            if not file_path.exists():
                return FileReadOutput(
                    success=False,
                    error=f"文件不存在: {input_data.file_path}"
                )

            if not file_path.is_file():
                return FileReadOutput(
                    success=False,
                    error=f"路径不是文件: {input_data.file_path}"
                )

            # 读取文件内容
            with open(file_path, encoding=input_data.encoding) as f:
                content = f.read()

            file_size = file_path.stat().st_size

            return FileReadOutput(
                success=True,
                result=content,
                file_path=str(file_path),
                file_size=file_size
            )

        except Exception as e:
            return FileReadOutput(
                success=False,
                error=f"读取文件失败: {e}"
            )

    async def _write_file(self, input_data: FileWriteInput) -> FileWriteOutput:
        """写入文件"""
        try:
            file_path = Path(input_data.file_path)

            # 确保目录存在
            file_path.parent.mkdir(parents=True, exist_ok=True)

            # 写入文件
            with open(file_path, input_data.mode, encoding=input_data.encoding) as f:
                bytes_written = f.write(input_data.content)

            return FileWriteOutput(
                success=True,
                result=f"文件写入成功: {input_data.file_path}",
                file_path=str(file_path),
                bytes_written=bytes_written
            )

        except Exception as e:
            return FileWriteOutput(
                success=False,
                error=f"写入文件失败: {e}"
            )

    async def _list_files(self, input_data: FileListInput) -> FileListOutput:
        """列出文件"""
        try:
            directory_path = Path(input_data.directory_path)

            if not directory_path.exists():
                return FileListOutput(
                    success=False,
                    error=f"目录不存在: {input_data.directory_path}"
                )

            if not directory_path.is_dir():
                return FileListOutput(
                    success=False,
                    error=f"路径不是目录: {input_data.directory_path}"
                )

            # 搜索文件
            if input_data.recursive:
                files = list(directory_path.rglob(input_data.pattern))
            else:
                files = list(directory_path.glob(input_data.pattern))

            # 构建文件信息
            file_list = []
            for file_path in files:
                if file_path.is_file():
                    stat = file_path.stat()
                    file_list.append({
                        "name": file_path.name,
                        "path": str(file_path),
                        "size": stat.st_size,
                        "modified": stat.st_mtime,
                        "type": "file"
                    })
                elif file_path.is_dir():
                    stat = file_path.stat()
                    file_list.append({
                        "name": file_path.name,
                        "path": str(file_path),
                        "size": 0,
                        "modified": stat.st_mtime,
                        "type": "directory"
                    })

            return FileListOutput(
                success=True,
                result=file_list,
                directory_path=str(directory_path),
                total_files=len(file_list)
            )

        except Exception as e:
            return FileListOutput(
                success=False,
                error=f"列出文件失败: {e}"
            )

    async def _get_file_info(self, input_data: FileInfoInput) -> FileInfoOutput:
        """获取文件信息"""
        try:
            file_path = Path(input_data.file_path)

            if not file_path.exists():
                return FileInfoOutput(
                    success=False,
                    error=f"文件不存在: {input_data.file_path}"
                )

            stat = file_path.stat()

            file_info = {
                "name": file_path.name,
                "path": str(file_path),
                "size": stat.st_size,
                "created": stat.st_ctime,
                "modified": stat.st_mtime,
                "accessed": stat.st_atime,
                "is_file": file_path.is_file(),
                "is_dir": file_path.is_dir(),
                "is_symlink": file_path.is_symlink(),
                "permissions": oct(stat.st_mode)[-3:],
                "owner": stat.st_uid,
                "group": stat.st_gid
            }

            return FileInfoOutput(
                success=True,
                result=file_info,
                file_path=str(file_path)
            )

        except Exception as e:
            return FileInfoOutput(
                success=False,
                error=f"获取文件信息失败: {e}"
            )

    def get_supported_operations(self) -> dict[str, str]:
        """获取支持的操作"""
        return {
            "读取文件": "FileReadInput",
            "写入文件": "FileWriteInput",
            "列出文件": "FileListInput",
            "获取文件信息": "FileInfoInput"
        }

    def get_safety_notes(self) -> list[str]:
        """获取安全注意事项"""
        return [
            "只允许访问项目目录下的文件",
            "禁止访问系统关键目录",
            "文件写入会覆盖现有文件",
            "建议在测试环境中使用"
        ]
