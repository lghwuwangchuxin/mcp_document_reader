"""
MCP Document Reader 主入口

支持以模块方式运行：
    python -m mcp_document_reader          # 启动 MCP 服务器
    python -m mcp_document_reader --help   # 查看帮助
"""

from .server.app import main

if __name__ == "__main__":
    main()
