"""
MCP 服务器应用入口

提供命令行参数解析和服务启动逻辑。
"""

import argparse
import logging
import sys

import anyio

from ..config import config
from ..readers import DocumentReaderFactory
from .transports import run_stdio, run_sse


# 配置日志
logging.basicConfig(
    level=getattr(logging, config.log_level),
    format=config.log_format,
    stream=sys.stderr
)
logger = logging.getLogger(config.server_name)


def print_info(transport: str, host: str = None, port: int = None):
    """
    打印服务信息

    Args:
        transport: 传输模式 (stdio/sse)
        host: SSE 监听地址
        port: SSE 监听端口
    """
    formats = DocumentReaderFactory.get_supported_formats()

    print(f"MCP 文档读取服务 v{config.server_version}", file=sys.stderr)
    print("=" * 50, file=sys.stderr)
    print(f"传输模式: {transport.upper()}", file=sys.stderr)

    if transport == "sse" and host and port:
        print(f"服务地址: http://{host}:{port}", file=sys.stderr)
        print(f"SSE 端点: http://{host}:{port}{config.sse_endpoint}", file=sys.stderr)

    print("-" * 50, file=sys.stderr)
    print("支持的文档格式:", file=sys.stderr)
    print("  - 文本文件: " + ", ".join(config.text_extensions[:6]), file=sys.stderr)
    print(f"  - PDF: {'已启用' if formats['pdf'] else '未安装 PyPDF2'}", file=sys.stderr)
    print(f"  - Word: {'已启用' if formats['docx'] else '未安装 python-docx'}", file=sys.stderr)
    print(f"  - PowerPoint: {'已启用' if formats['pptx'] else '未安装 python-pptx'}", file=sys.stderr)
    print(f"  - Excel: {'已启用' if formats['xlsx'] else '未安装 openpyxl'}", file=sys.stderr)
    print("-" * 50, file=sys.stderr)
    print("配置信息:", file=sys.stderr)
    print(f"  - 最大文件大小: {config.max_file_size / 1024 / 1024:.0f}MB", file=sys.stderr)
    print(f"  - 默认最大长度: {config.default_max_length} 字符", file=sys.stderr)
    print(f"  - Excel 行限制: {config.excel_max_rows} 行", file=sys.stderr)
    print("=" * 50, file=sys.stderr)


def main():
    """主入口函数"""
    parser = argparse.ArgumentParser(
        description="MCP 文档读取服务 - 支持 stdio 和 SSE 两种传输方式",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
示例:
  # stdio 模式（默认，用于 Claude Desktop）
  python -m mcp_document_reader
  python -m mcp_document_reader --transport stdio

  # SSE 模式（用于 Claude Code 或 Web 客户端）
  python -m mcp_document_reader --transport sse
  python -m mcp_document_reader --transport sse --port 9000
  python -m mcp_document_reader --transport sse --host 127.0.0.1 --port 8080

配置文件:
  配置参数在 config.yaml 中定义，支持环境变量覆盖：
  - MCP_CONFIG_PATH: 配置文件路径
  - MCP_SSE_HOST: SSE 监听地址
  - MCP_SSE_PORT: SSE 监听端口
  - MCP_LOG_LEVEL: 日志级别

Claude Code 配置:
  在 .claude/settings.json 中添加:
  {{
    "mcpServers": {{
      "document-reader": {{
        "url": "http://localhost:{config.sse_port}/sse"
      }}
    }}
  }}
        """
    )

    parser.add_argument(
        "--transport", "-t",
        choices=["stdio", "sse"],
        default=config.default_transport,
        help=f"传输方式: stdio 或 sse（默认: {config.default_transport}）"
    )
    parser.add_argument(
        "--host", "-H",
        default=config.sse_host,
        help=f"SSE 模式的监听地址（默认: {config.sse_host}）"
    )
    parser.add_argument(
        "--port", "-p",
        type=int,
        default=config.sse_port,
        help=f"SSE 模式的监听端口（默认: {config.sse_port}）"
    )

    args = parser.parse_args()

    print_info(args.transport, args.host, args.port)

    if args.transport == "stdio":
        print("服务运行中（stdio 模式）...", file=sys.stderr)
        anyio.run(run_stdio)
    else:
        print("服务运行中（SSE 模式）...", file=sys.stderr)
        run_sse(args.host, args.port)


if __name__ == "__main__":
    main()