"""
配置管理模块
"""

import os

from dotenv import load_dotenv
from pydantic import BaseSettings, Field

load_dotenv()


class Settings(BaseSettings):
    """应用配置"""

    # 应用基本配置
    app_name: str = "AI Agent"
    app_version: str = "0.1.0"
    debug: bool = Field(default=False, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")

    # OpenAI配置
    openai_api_key: str = Field(..., env="OPENAI_API_KEY")
    openai_base_url: str | None = Field(default=None, env="OPENAI_BASE_URL")
    openai_model: str = Field(default="gpt-4", env="OPENAI_MODEL")
    openai_max_tokens: int = Field(default=1000, env="OPENAI_MAX_TOKENS")
    openai_temperature: float = Field(default=0.7, env="OPENAI_TEMPERATURE")

    # 数据库配置
    database_url: str | None = Field(default=None, env="DATABASE_URL")

    # Redis配置
    redis_url: str | None = Field(default="redis://localhost:6379", env="REDIS_URL")

    # 安全配置
    secret_key: str = Field(default="your-secret-key-change-in-production", env="SECRET_KEY")
    allowed_hosts: list = Field(default=["localhost", "127.0.0.1"], env="ALLOWED_HOSTS")

    # 工具配置
    google_search_api_key: str | None = Field(default=None, env="GOOGLE_SEARCH_API_KEY")
    google_search_engine_id: str | None = Field(default=None, env="GOOGLE_SEARCH_ENGINE_ID")

    # 文件存储配置
    file_storage_path: str = Field(default="./data/files", env="FILE_STORAGE_PATH")
    max_file_size: int = Field(default=10485760, env="MAX_FILE_SIZE")  # 10MB

    # 记忆配置
    max_memory_items: int = Field(default=1000, env="MAX_MEMORY_ITEMS")
    max_conversation_history: int = Field(default=100, env="MAX_CONVERSATION_HISTORY")
    max_task_history: int = Field(default=200, env="MAX_TASK_HISTORY")

    # API配置
    api_host: str = Field(default="0.0.0.0", env="API_HOST")
    api_port: int = Field(default=8000, env="API_PORT")
    api_workers: int = Field(default=1, env="API_WORKERS")

    class Config:
        env_file = ".env"
        case_sensitive = False


# 全局配置实例
settings = Settings()


def get_settings() -> Settings:
    """获取配置实例"""
    return settings


def validate_config() -> bool:
    """验证配置"""
    try:
        # 检查必要的配置
        if not settings.openai_api_key:
            print("错误: OPENAI_API_KEY 是必需的")
            return False

        # 检查文件存储路径
        os.makedirs(settings.file_storage_path, exist_ok=True)

        print("配置验证通过")
        return True

    except Exception as e:
        print(f"配置验证失败: {e}")
        return False


def print_config_summary():
    """打印配置摘要"""
    print("=== AI Agent 配置摘要 ===")
    print(f"应用名称: {settings.app_name}")
    print(f"版本: {settings.app_version}")
    print(f"调试模式: {settings.debug}")
    print(f"日志级别: {settings.log_level}")
    print(f"OpenAI模型: {settings.openai_model}")
    print(f"API地址: {settings.api_host}:{settings.api_port}")
    print(f"文件存储路径: {settings.file_storage_path}")
    print("========================")
