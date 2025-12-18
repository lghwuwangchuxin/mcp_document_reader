"""
配置设置类

使用单例模式管理应用配置，从 config.yaml 加载配置，支持环境变量覆盖。
"""

import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml


class ConfigurationError(Exception):
    """配置错误异常"""
    pass


class Config:
    """
    配置管理类（单例模式）

    从 config.yaml 加载配置，支持环境变量覆盖。

    属性优先级：环境变量 > 配置文件 > 默认值
    """
    _instance: Optional['Config'] = None
    _initialized: bool = False

    def __new__(cls) -> 'Config':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if Config._initialized:
            return

        self._config: Dict[str, Any] = {}
        self._load_config()
        Config._initialized = True

    def _load_config(self) -> None:
        """加载配置文件"""
        config_path = self._find_config_file()

        if config_path and config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                self._config = yaml.safe_load(f) or {}
        else:
            self._config = self._get_default_config()

    def _find_config_file(self) -> Optional[Path]:
        """
        查找配置文件

        搜索优先级：
        1. 环境变量 MCP_CONFIG_PATH 指定的路径
        2. 用户配置目录 ~/.mcp_document_reader/config.yaml
        3. 包内默认配置文件（始终存在）
        """
        search_paths = [
            # 环境变量指定的路径（最高优先级）
            Path(os.environ.get('MCP_CONFIG_PATH', '')),
            # 用户配置目录（用于用户自定义配置）
            Path.home() / '.mcp_document_reader' / 'config.yaml',
            # 包内配置文件（默认配置）
            Path(__file__).parent / 'config.yaml',
        ]

        for path in search_paths:
            if path.exists() and path.is_file():
                return path

        return None

    def _get_default_config(self) -> Dict[str, Any]:
        """获取默认配置"""
        return {
            'server': {
                'name': 'document-reader',
                'version': '1.0.0',
                'transport': {
                    'default': 'stdio',
                    'sse': {
                        'host': '0.0.0.0',
                        'port': 8000,
                        'message_endpoint': '/messages/',
                        'sse_endpoint': '/sse',
                        'health_endpoint': '/health',
                    }
                }
            },
            'logging': {
                'level': 'INFO',
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            },
            'document': {
                'max_file_size': 10 * 1024 * 1024,
                'default_max_length': 10000,
                'max_list_files': 50,
                'excel': {
                    'max_rows': 100,
                    'max_columns': 20
                },
                'text_extensions': [
                    '.txt', '.md', '.csv', '.json', '.xml', '.html', '.htm',
                    '.py', '.js', '.ts', '.java', '.c', '.cpp', '.go', '.rs'
                ],
                'default_extensions': '.txt,.md,.pdf,.docx,.pptx,.xlsx',
                'file_type_descriptions': {
                    '.txt': '文本文件',
                    '.md': 'Markdown 文档',
                    '.pdf': 'PDF 文档',
                    '.docx': 'Word 文档',
                    '.pptx': 'PowerPoint 演示文稿',
                    '.xlsx': 'Excel 工作簿',
                    '.py': 'Python 脚本',
                }
            },
            'claude': {
                'model': 'claude-sonnet-4-20250514',
                'max_tokens': 4096,
                'system_prompt': '你是一个智能文档助手...'
            }
        }

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值，支持点号分隔的嵌套键"""
        keys = key.split('.')
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def reload(self) -> None:
        """重新加载配置"""
        self._config = {}
        self._load_config()

    # ==================== 服务器配置 ====================

    @property
    def server_name(self) -> str:
        return self.get('server.name', 'document-reader')

    @property
    def server_version(self) -> str:
        return self.get('server.version', '1.0.0')

    @property
    def default_transport(self) -> str:
        return self.get('server.transport.default', 'stdio')

    @property
    def sse_host(self) -> str:
        return os.environ.get('MCP_SSE_HOST', self.get('server.transport.sse.host', '0.0.0.0'))

    @property
    def sse_port(self) -> int:
        env_port = os.environ.get('MCP_SSE_PORT')
        if env_port:
            return int(env_port)
        return self.get('server.transport.sse.port', 8000)

    @property
    def message_endpoint(self) -> str:
        return self.get('server.transport.sse.message_endpoint', '/messages/')

    @property
    def sse_endpoint(self) -> str:
        return self.get('server.transport.sse.sse_endpoint', '/sse')

    @property
    def health_endpoint(self) -> str:
        return self.get('server.transport.sse.health_endpoint', '/health')

    # ==================== 日志配置 ====================

    @property
    def log_level(self) -> str:
        return os.environ.get('MCP_LOG_LEVEL', self.get('logging.level', 'INFO'))

    @property
    def log_format(self) -> str:
        return self.get('logging.format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')

    # ==================== 文档配置 ====================

    @property
    def max_file_size(self) -> int:
        return self.get('document.max_file_size', 10 * 1024 * 1024)

    @property
    def default_max_length(self) -> int:
        return self.get('document.default_max_length', 10000)

    @property
    def max_list_files(self) -> int:
        return self.get('document.max_list_files', 50)

    @property
    def excel_max_rows(self) -> int:
        return self.get('document.excel.max_rows', 100)

    @property
    def excel_max_columns(self) -> int:
        return self.get('document.excel.max_columns', 20)

    @property
    def text_extensions(self) -> List[str]:
        return self.get('document.text_extensions', ['.txt', '.md', '.csv', '.json', '.xml', '.html', '.htm'])

    @property
    def default_extensions(self) -> str:
        return self.get('document.default_extensions', '.txt,.md,.pdf,.docx,.pptx,.xlsx')

    @property
    def file_type_descriptions(self) -> Dict[str, str]:
        return self.get('document.file_type_descriptions', {})

    # ==================== Claude 配置 ====================

    @property
    def claude_model(self) -> str:
        return os.environ.get('CLAUDE_MODEL', self.get('claude.model', 'claude-sonnet-4-20250514'))

    @property
    def claude_max_tokens(self) -> int:
        env_tokens = os.environ.get('CLAUDE_MAX_TOKENS')
        if env_tokens:
            return int(env_tokens)
        return self.get('claude.max_tokens', 4096)

    @property
    def claude_system_prompt(self) -> str:
        return self.get('claude.system_prompt', '')


# 全局配置实例
config = Config()
