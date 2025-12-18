"""
配置管理模块

使用单例模式管理应用配置，支持 YAML 配置文件和环境变量覆盖。

使用示例：
    from mcp_document_reader.config import config

    print(config.server_name)
    print(config.max_file_size)
"""

from .settings import Config, config, ConfigurationError

__all__ = ["Config", "config", "ConfigurationError"]