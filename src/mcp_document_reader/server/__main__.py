"""
MCP 服务器主入口

支持以模块方式运行：
    python -m mcp_document_reader.server          # 启动服务器
    python -m mcp_document_reader.server --help   # 查看帮助
"""

from .app import main

if __name__ == "__main__":
    main()
