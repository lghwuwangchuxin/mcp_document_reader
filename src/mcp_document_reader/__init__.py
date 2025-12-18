"""
MCP Document Reader - 多格式文档读取服务

基于 MCP (Model Context Protocol) 的文档读取服务，支持与 Claude 集成。

主要模块：
- config: 配置管理（单例模式）
- readers: 文档读取器（策略模式 + 工厂模式）
- server: MCP 服务器
- client: Claude 客户端

使用示例：
    from mcp_document_reader import Config, DocumentReaderFactory

    config = Config()
    reader = DocumentReaderFactory.create(Path("document.pdf"))
    content = reader.read()
"""

__version__ = "1.0.0"
__author__ = "MCP Document Reader Team"

from .config import Config, config
from .readers import (
    BaseDocumentReader,
    TextDocumentReader,
    PDFDocumentReader,
    WordDocumentReader,
    PowerPointDocumentReader,
    ExcelDocumentReader,
    DocumentReaderFactory,
    read_document,
    get_document_info,
    DocumentReadError,
    UnsupportedFormatError,
)

__all__ = [
    # 版本
    "__version__",
    # 配置
    "Config",
    "config",
    # 读取器
    "BaseDocumentReader",
    "TextDocumentReader",
    "PDFDocumentReader",
    "WordDocumentReader",
    "PowerPointDocumentReader",
    "ExcelDocumentReader",
    "DocumentReaderFactory",
    "read_document",
    "get_document_info",
    # 异常
    "DocumentReadError",
    "UnsupportedFormatError",
]