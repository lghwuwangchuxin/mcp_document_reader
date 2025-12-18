"""
MCP 服务器模块

提供 MCP 协议的服务端实现，支持 stdio 和 SSE 两种传输方式。

使用示例：
    # stdio 模式
    from mcp_document_reader.server import run_stdio
    anyio.run(run_stdio)

    # SSE 模式
    from mcp_document_reader.server import run_sse
    run_sse(host="0.0.0.0", port=8000)
"""

from .tools import get_tools
from .handlers import handle_tool_call
from .transports import run_stdio, run_sse, create_sse_app
from .app import main, print_info

__all__ = [
    # 工具定义
    "get_tools",
    # 工具处理
    "handle_tool_call",
    # 传输层
    "run_stdio",
    "run_sse",
    "create_sse_app",
    # 应用入口
    "main",
    "print_info",
]