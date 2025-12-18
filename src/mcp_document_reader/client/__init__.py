"""
Claude 客户端模块

提供与 Claude API 集成的文档分析客户端。

使用示例：
    from mcp_document_reader.client import DocumentReaderClaude

    client = DocumentReaderClaude()
    await client.connect_mcp_server()
    response = await client.chat("读取 document.pdf 并总结")
    await client.disconnect()
"""

from .claude_client import DocumentReaderClaude
from .cli import interactive_session, analyze_document, main

__all__ = [
    "DocumentReaderClaude",
    "interactive_session",
    "analyze_document",
    "main",
]
