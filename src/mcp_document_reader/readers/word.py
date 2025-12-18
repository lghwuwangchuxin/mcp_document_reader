"""
Word 文档读取器

使用 python-docx 库读取 .docx 格式文档。
"""

from pathlib import Path
from typing import Dict, List, Optional

from .base import BaseDocumentReader, UnsupportedFormatError

# 检查 python-docx 是否可用
try:
    from docx import Document
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False


class WordDocumentReader(BaseDocumentReader):
    """
    Word 文档读取器

    依赖 python-docx 库，支持：
    - 提取段落文本
    - 提取表格内容
    - 获取段落和表格数量
    """

    def __init__(self, file_path: Path):
        if not HAS_DOCX:
            raise UnsupportedFormatError(
                "Word 支持未安装，请安装 python-docx: pip install python-docx"
            )
        super().__init__(file_path)

    @property
    def supported_extensions(self) -> List[str]:
        return ['.docx']

    def read(self, page_range: Optional[str] = None) -> str:
        """
        读取 Word 文档内容

        Args:
            page_range: 忽略（Word 文档不支持页码范围）

        Returns:
            文档文本内容
        """
        doc = Document(self.file_path)
        content = []

        # 读取段落
        for para in doc.paragraphs:
            if para.text.strip():
                content.append(para.text)

        # 读取表格
        for table in doc.tables:
            for row in table.rows:
                row_text = []
                for cell in row.cells:
                    if cell.text.strip():
                        row_text.append(cell.text.strip())
                if row_text:
                    content.append(" | ".join(row_text))

        return "\n".join(content)

    def get_metadata(self) -> Dict:
        """
        获取 Word 文档元数据

        Returns:
            包含段落数和表格数的字典
        """
        info = self.get_file_info()
        doc = Document(self.file_path)
        info['paragraph_count'] = len(doc.paragraphs)
        info['table_count'] = len(doc.tables)
        return info


def is_docx_available() -> bool:
    """检查 Word 支持是否可用"""
    return HAS_DOCX
