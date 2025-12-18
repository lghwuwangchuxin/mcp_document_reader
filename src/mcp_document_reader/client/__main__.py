"""
Claude 客户端主入口

支持以模块方式运行：
    python -m mcp_document_reader.client          # 交互式对话
    python -m mcp_document_reader.client --help   # 查看帮助
"""

from .cli import main

if __name__ == "__main__":
    main()
