"""
MCP 工具定义

定义服务提供的所有工具及其输入模式。
"""

from typing import List

from mcp.types import Tool

from ..config import config


def get_tools() -> List[Tool]:
    """
    获取所有可用工具列表

    Returns:
        Tool 对象列表，包含工具名称、描述和输入模式
    """
    return [
        Tool(
            name="read_document",
            description="读取指定路径的文档内容，支持 txt、md、pdf、docx、pptx、xlsx 格式",
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "文档的完整路径或相对路径"
                    },
                    "max_length": {
                        "type": "integer",
                        "description": f"最大返回长度（字符数），默认 {config.default_max_length}",
                        "default": config.default_max_length
                    },
                    "page_range": {
                        "type": "string",
                        "description": "页码范围，如 '1-3' 或 '1,3,5'（仅PDF/PPTX）"
                    }
                },
                "required": ["file_path"]
            }
        ),
        Tool(
            name="list_documents",
            description="列出指定目录下的文档文件",
            inputSchema={
                "type": "object",
                "properties": {
                    "directory_path": {
                        "type": "string",
                        "description": "目录路径，默认为当前目录",
                        "default": "."
                    },
                    "extensions": {
                        "type": "string",
                        "description": f"文件扩展名过滤，如 '.txt,.md,.pdf'",
                        "default": config.default_extensions
                    },
                    "recursive": {
                        "type": "boolean",
                        "description": "是否递归搜索子目录",
                        "default": False
                    }
                }
            }
        ),
        Tool(
            name="get_document_info",
            description="获取文档的元数据信息",
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "文档的完整路径"
                    }
                },
                "required": ["file_path"]
            }
        )
    ]