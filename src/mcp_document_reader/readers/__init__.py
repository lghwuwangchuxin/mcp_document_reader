"""
文档读取器模块

使用策略模式（Strategy Pattern）和工厂模式（Factory Pattern）实现多格式文档读取。

设计模式说明：
- 策略模式: 每种文档类型对应一个读取策略，通过统一接口进行读取
- 工厂模式: DocumentReaderFactory 根据文件类型创建对应的读取器实例
- 模板方法模式: BaseDocumentReader 定义读取流程的模板

使用示例：
    from mcp_document_reader.readers import DocumentReaderFactory, read_document

    # 使用工厂模式
    reader = DocumentReaderFactory.create(Path("document.pdf"))
    content = reader.read()

    # 使用便捷函数
    content = read_document("document.pdf")
"""

from .base import BaseDocumentReader, DocumentReadError, UnsupportedFormatError
from .text import TextDocumentReader
from .pdf import PDFDocumentReader
from .word import WordDocumentReader
from .pptx import PowerPointDocumentReader
from .excel import ExcelDocumentReader
from .binary import BinaryDocumentReader
from .factory import DocumentReaderFactory, read_document, get_document_info

__all__ = [
    # 基类和异常
    "BaseDocumentReader",
    "DocumentReadError",
    "UnsupportedFormatError",
    # 具体读取器
    "TextDocumentReader",
    "PDFDocumentReader",
    "WordDocumentReader",
    "PowerPointDocumentReader",
    "ExcelDocumentReader",
    "BinaryDocumentReader",
    # 工厂
    "DocumentReaderFactory",
    # 便捷函数
    "read_document",
    "get_document_info",
]
