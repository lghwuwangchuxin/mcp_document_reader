"""
MCP 工具处理器

实现各工具的具体业务逻辑。
"""

import logging
from pathlib import Path
from typing import Any, Dict, List

from mcp.types import TextContent

from ..config import config
from ..readers import DocumentReaderFactory, DocumentReadError


logger = logging.getLogger(config.server_name)


async def handle_tool_call(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
    """
    处理工具调用

    Args:
        name: 工具名称
        arguments: 工具参数

    Returns:
        TextContent 列表

    Raises:
        ValueError: 未知工具名称
    """
    handlers = {
        "read_document": handle_read_document,
        "list_documents": handle_list_documents,
        "get_document_info": handle_get_document_info,
    }

    handler = handlers.get(name)
    if handler:
        return await handler(arguments)

    raise ValueError(f"未知工具: {name}")


async def handle_read_document(arguments: Dict[str, Any]) -> List[TextContent]:
    """
    读取文档内容

    Args:
        arguments: 包含 file_path, max_length, page_range 参数

    Returns:
        包含文档内容的 TextContent 列表
    """
    file_path = arguments["file_path"]
    max_length = arguments.get("max_length", config.default_max_length)
    page_range = arguments.get("page_range")

    try:
        path = Path(file_path)

        # 使用工厂创建读取器并读取内容
        reader = DocumentReaderFactory.create(path)
        content = reader.read(page_range)

        # 截断内容
        if len(content) > max_length:
            content = content[:max_length] + f"\n\n...（已截断，原始长度：{len(content)} 字符）"

        # 获取文件信息
        info = reader.get_file_info()

        return [TextContent(
            type="text",
            text=(
                f"文件：{info['name']}\n"
                f"大小：{info['size']} 字节\n"
                f"类型：{info['file_type']}\n\n"
                f"内容：\n{content}"
            )
        )]

    except FileNotFoundError as e:
        return [TextContent(type="text", text=f"错误：{str(e)}")]
    except DocumentReadError as e:
        return [TextContent(type="text", text=f"错误：{str(e)}")]
    except Exception as e:
        logger.exception(f"读取文件出错: {file_path}")
        return [TextContent(type="text", text=f"读取文件时出错：{str(e)}")]


async def handle_list_documents(arguments: Dict[str, Any]) -> List[TextContent]:
    """
    列出目录中的文档

    Args:
        arguments: 包含 directory_path, extensions, recursive 参数

    Returns:
        包含文档列表的 TextContent 列表
    """
    directory_path = Path(arguments.get("directory_path", "."))
    extensions_str = arguments.get("extensions", config.default_extensions)
    extensions = [ext.strip().lower() for ext in extensions_str.split(",")]
    recursive = arguments.get("recursive", False)

    if not directory_path.exists():
        return [TextContent(type="text", text=f"错误：目录 '{directory_path}' 不存在")]

    if not directory_path.is_dir():
        return [TextContent(type="text", text=f"错误：'{directory_path}' 不是目录")]

    try:
        files = []
        pattern = "**/*" if recursive else "*"

        for file_path in directory_path.glob(pattern):
            if file_path.is_file() and (not extensions or file_path.suffix.lower() in extensions):
                files.append({
                    "name": file_path.name,
                    "path": str(file_path),
                    "size": file_path.stat().st_size,
                    "type": _get_file_type_description(file_path)
                })

        if not files:
            return [TextContent(
                type="text",
                text=f"在 '{directory_path}' 中未找到符合条件的文档文件"
            )]

        # 格式化输出
        max_files = config.max_list_files
        files_text = "\n".join([
            f"{i + 1}. {f['name']} ({f['type']}, {f['size']:,} 字节)\n   路径: {f['path']}"
            for i, f in enumerate(files[:max_files])
        ])

        if len(files) > max_files:
            files_text += f"\n\n... 还有 {len(files) - max_files} 个文件未显示"

        return [TextContent(type="text", text=f"找到 {len(files)} 个文档文件:\n\n{files_text}")]

    except Exception as e:
        logger.exception(f"扫描目录出错: {directory_path}")
        return [TextContent(type="text", text=f"扫描目录时出错：{str(e)}")]


async def handle_get_document_info(arguments: Dict[str, Any]) -> List[TextContent]:
    """
    获取文档元数据

    Args:
        arguments: 包含 file_path 参数

    Returns:
        包含元数据信息的 TextContent 列表
    """
    file_path = arguments["file_path"]

    try:
        path = Path(file_path)

        # 使用工厂创建读取器并获取元数据
        reader = DocumentReaderFactory.create(path)
        metadata = reader.get_metadata()

        # 格式化输出
        info_lines = [
            "文档信息：",
            f"文件名: {metadata.get('name', '')}",
            f"完整路径: {metadata.get('path', '')}",
            f"文件类型: {metadata.get('file_type', '')}",
            f"MIME 类型: {metadata.get('mime_type', '')}",
            f"大小: {metadata.get('size', 0):,} 字节 ({metadata.get('size_kb', 0):.2f} KB)",
            f"创建时间: {metadata.get('created_time', '')}",
            f"修改时间: {metadata.get('modified_time', '')}",
            f"最后访问: {metadata.get('accessed_time', '')}",
        ]

        # 添加格式特定信息
        if 'page_count' in metadata:
            info_lines.append(f"PDF 页数: {metadata['page_count']}")
        if 'pdf_metadata' in metadata:
            info_lines.append("PDF 元数据:")
            for key, value in metadata['pdf_metadata'].items():
                info_lines.append(f"  {key}: {value}")

        if 'paragraph_count' in metadata:
            info_lines.append(f"段落数量: {metadata['paragraph_count']}")
        if 'table_count' in metadata:
            info_lines.append(f"表格数量: {metadata['table_count']}")

        if 'slide_count' in metadata:
            info_lines.append(f"幻灯片数量: {metadata['slide_count']}")

        if 'sheet_count' in metadata:
            info_lines.append(f"工作表数量: {metadata['sheet_count']}")
        if 'sheet_names' in metadata:
            info_lines.append(f"工作表名: {', '.join(metadata['sheet_names'])}")

        if 'line_count' in metadata:
            info_lines.append(f"行数: {metadata['line_count']}")
        if 'char_count' in metadata:
            info_lines.append(f"字符数: {metadata['char_count']}")

        return [TextContent(type="text", text="\n".join(info_lines))]

    except FileNotFoundError as e:
        return [TextContent(type="text", text=f"错误：{str(e)}")]
    except DocumentReadError as e:
        return [TextContent(type="text", text=f"错误：{str(e)}")]
    except Exception as e:
        logger.exception(f"获取文件信息出错: {file_path}")
        return [TextContent(type="text", text=f"获取文件信息时出错：{str(e)}")]


def _get_file_type_description(file_path: Path) -> str:
    """
    获取文件类型描述

    Args:
        file_path: 文件路径

    Returns:
        文件类型描述字符串
    """
    ext = file_path.suffix.lower()
    descriptions = config.file_type_descriptions
    return descriptions.get(ext, '未知类型')