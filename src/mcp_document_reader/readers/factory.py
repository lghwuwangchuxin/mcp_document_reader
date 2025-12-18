"""
文档读取器工厂

使用工厂模式根据文件类型创建对应的读取器实例。
"""

from pathlib import Path
from typing import Dict, Optional, Type

from ..config import config
from .base import BaseDocumentReader
from .text import TextDocumentReader
from .pdf import PDFDocumentReader, is_pdf_available
from .word import WordDocumentReader, is_docx_available
from .pptx import PowerPointDocumentReader, is_pptx_available
from .excel import ExcelDocumentReader, is_xlsx_available
from .binary import BinaryDocumentReader


class DocumentReaderFactory:
    """
    文档读取器工厂

    根据文件类型创建对应的读取器实例，
    支持动态注册新的读取器类型。
    """

    # 注册的读取器映射
    _readers: Dict[str, Type[BaseDocumentReader]] = {}

    @classmethod
    def register(cls, extensions: list, reader_class: Type[BaseDocumentReader]) -> None:
        """
        注册文档读取器

        Args:
            extensions: 支持的文件扩展名列表
            reader_class: 读取器类
        """
        for ext in extensions:
            cls._readers[ext.lower()] = reader_class

    @classmethod
    def create(cls, file_path: Path) -> BaseDocumentReader:
        """
        创建文档读取器

        Args:
            file_path: 文件路径

        Returns:
            对应类型的文档读取器实例
        """
        ext = file_path.suffix.lower()

        if ext in cls._readers:
            return cls._readers[ext](file_path)

        # 检查是否为文本文件
        if ext in config.text_extensions:
            return TextDocumentReader(file_path)

        # 默认返回二进制读取器
        return BinaryDocumentReader(file_path)

    @classmethod
    def get_supported_formats(cls) -> Dict[str, bool]:
        """
        获取支持的格式及其可用状态

        Returns:
            格式名称到可用状态的映射
        """
        return {
            'pdf': is_pdf_available(),
            'docx': is_docx_available(),
            'pptx': is_pptx_available(),
            'xlsx': is_xlsx_available(),
            'text': True,
        }

    @classmethod
    def is_supported(cls, file_path: Path) -> bool:
        """
        检查文件是否支持读取

        Args:
            file_path: 文件路径

        Returns:
            是否支持该文件类型
        """
        ext = file_path.suffix.lower()
        return ext in cls._readers or ext in config.text_extensions


def _register_default_readers() -> None:
    """注册默认的文档读取器"""
    # 注册文本文件读取器
    DocumentReaderFactory.register(config.text_extensions, TextDocumentReader)

    # 注册 PDF 读取器
    if is_pdf_available():
        DocumentReaderFactory.register(['.pdf'], PDFDocumentReader)

    # 注册 Word 读取器
    if is_docx_available():
        DocumentReaderFactory.register(['.docx'], WordDocumentReader)

    # 注册 PowerPoint 读取器
    if is_pptx_available():
        DocumentReaderFactory.register(['.pptx'], PowerPointDocumentReader)

    # 注册 Excel 读取器
    if is_xlsx_available():
        DocumentReaderFactory.register(['.xlsx', '.xls'], ExcelDocumentReader)


# 模块加载时自动注册默认读取器
_register_default_readers()


# ==================== 便捷函数 ====================

def read_document(
    file_path: str,
    page_range: Optional[str] = None,
    max_length: Optional[int] = None
) -> str:
    """
    读取文档的便捷函数

    Args:
        file_path: 文件路径
        page_range: 页码范围（仅适用于分页文档）
        max_length: 最大返回长度

    Returns:
        文档内容
    """
    path = Path(file_path)
    reader = DocumentReaderFactory.create(path)
    content = reader.read(page_range)

    # 截断内容
    max_len = max_length or config.default_max_length
    if len(content) > max_len:
        content = content[:max_len] + f"\n\n...（已截断，原始长度：{len(content)} 字符）"

    return content


def get_document_info(file_path: str) -> Dict:
    """
    获取文档信息的便捷函数

    Args:
        file_path: 文件路径

    Returns:
        文档元数据
    """
    path = Path(file_path)
    reader = DocumentReaderFactory.create(path)
    return reader.get_metadata()
