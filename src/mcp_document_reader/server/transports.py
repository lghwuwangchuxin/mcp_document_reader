"""
MCP 传输层实现

支持 stdio 和 SSE 两种传输方式。
"""

import logging
from typing import List

import anyio
import uvicorn
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

from mcp.server import NotificationOptions, Server
from mcp.server.models import InitializationOptions
from mcp.server.sse import SseServerTransport
from mcp.types import TextContent, Tool
import mcp.server.stdio

from ..config import config
from ..readers import DocumentReaderFactory
from .tools import get_tools
from .handlers import handle_tool_call


logger = logging.getLogger(config.server_name)

# MCP 服务器实例
server = Server(config.server_name)


@server.list_tools()
async def handle_list_tools() -> List[Tool]:
    """列出可用的工具"""
    return get_tools()


@server.call_tool()
async def handle_call_tool_wrapper(name: str, arguments: dict) -> List[TextContent]:
    """处理工具调用（包装器）"""
    return await handle_tool_call(name, arguments)


# ==================== stdio 模式 ====================

async def run_stdio():
    """
    以 stdio 模式运行 MCP 服务器

    此模式用于与 Claude Desktop 集成，
    通过标准输入输出进行通信。
    """
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name=config.server_name,
                server_version=config.server_version,
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                )
            )
        )


# ==================== SSE 模式 ====================

def create_sse_app() -> Starlette:
    """
    创建 SSE 模式的 ASGI 应用

    Returns:
        配置好路由的 Starlette 应用
    """
    sse_transport = SseServerTransport(config.message_endpoint)

    async def handle_sse(request):
        """处理 SSE 连接"""
        async with sse_transport.connect_sse(
            request.scope, request.receive, request._send
        ) as streams:
            await server.run(
                streams[0],
                streams[1],
                InitializationOptions(
                    server_name=config.server_name,
                    server_version=config.server_version,
                    capabilities=server.get_capabilities(
                        notification_options=NotificationOptions(),
                        experimental_capabilities={},
                    )
                )
            )

    async def handle_messages(request):
        """处理客户端消息"""
        await sse_transport.handle_post_message(
            request.scope, request.receive, request._send
        )

    async def health_check(request):
        """健康检查端点"""
        formats = DocumentReaderFactory.get_supported_formats()
        return JSONResponse({
            "status": "ok",
            "service": config.server_name,
            "version": config.server_version,
            "transport": "sse",
            "formats": formats
        })

    routes = [
        Route(config.sse_endpoint, endpoint=handle_sse),
        Route(config.message_endpoint, endpoint=handle_messages, methods=["POST"]),
        Route(config.health_endpoint, endpoint=health_check),
        Route("/", endpoint=health_check),
    ]

    return Starlette(routes=routes)


def run_sse(host: str, port: int):
    """
    以 SSE 模式运行 MCP 服务器

    Args:
        host: 监听地址
        port: 监听端口
    """
    app = create_sse_app()

    logger.info(f"SSE 服务启动于 http://{host}:{port}")
    logger.info(f"SSE 端点: http://{host}:{port}{config.sse_endpoint}")
    logger.info(f"消息端点: http://{host}:{port}{config.message_endpoint}")
    logger.info(f"健康检查: http://{host}:{port}{config.health_endpoint}")

    uvicorn.run(app, host=host, port=port, log_level="info")