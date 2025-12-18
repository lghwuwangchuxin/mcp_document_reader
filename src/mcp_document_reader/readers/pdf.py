"""
PDF 文件读取器

使用 PyPDF2 库读取 PDF 文档，支持页码范围选择。
"""

from pathlib import Path
from typing import Dict, List, Optional

from .base import BaseDocumentReader, UnsupportedFormatError

# 检查 PyPDF2 是否可用
try:
    import PyPDF2
    HAS_PDF = True
except ImportError:
    HAS_PDF = False


class PDFDocumentReader(BaseDocumentReader):
    """
    PDF 文件读取器

    依赖 PyPDF2 库，支持：
    - 提取文本内容
    - 页码范围选择
    - PDF 元数据获取
    """

    def __init__(self, file_path: Path):
        if not HAS_PDF:
            raise UnsupportedFormatError(
                "PDF 支持未安装，请安装 PyPDF2: pip install PyPDF2"
            )
        super().__init__(file_path)

    @property
    def supported_extensions(self) -> List[str]:
        return ['.pdf']

    def read(self, page_range: Optional[str] = None) -> str:
        """
        读取 PDF 文件内容

        Args:
            page_range: 页码范围，如 "1-3" 或 "1,3,5"

        Returns:
            提取的文本内容
        """
        content = []

        with open(self.file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            total_pages = len(pdf_reader.pages)

            pages_to_read = (
                self._parse_page_range(page_range, total_pages)
                if page_range else range(total_pages)
            )

            for page_num in pages_to_read:
                if 0 <= page_num < total_pages:
                    page = pdf_reader.pages[page_num]
                    text = page.extract_text()
                    if text.strip():
                        content.append(f"=== 第 {page_num + 1} 页 ===\n{text}")

        return "\n\n".join(content) if content else "[PDF 文件无文本内容]"

    def get_metadata(self) -> Dict:
        """
        获取 PDF 文件元数据

        Returns:
            包含页数和 PDF 元数据的字典
        """
        info = self.get_file_info()

        with open(self.file_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            info['page_count'] = len(pdf_reader.pages)

            if pdf_reader.metadata:
                info['pdf_metadata'] = {
                    str(key): str(value)
                    for key, value in pdf_reader.metadata.items()
                }

        return info

    @staticmethod
    def _parse_page_range(page_range: str, total_pages: int) -> List[int]:
        """
        解析页码范围字符串

        Args:
            page_range: 页码范围，如 "1-3" 或 "1,3,5"
            total_pages: 总页数

        Returns:
            页码列表（从 0 开始）
        """
        pages = set()

        for part in page_range.split(','):
            part = part.strip()
            if '-' in part:
                start_str, end_str = part.split('-', 1)
                start = int(start_str.strip()) - 1 if start_str.strip() else 0
                end = int(end_str.strip()) - 1 if end_str.strip() else total_pages - 1
                pages.update(range(max(0, start), min(total_pages, end + 1)))
            else:
                try:
                    page_num = int(part.strip()) - 1
                    if 0 <= page_num < total_pages:
                        pages.add(page_num)
                except ValueError:
                    continue

        return sorted(pages)


def is_pdf_available() -> bool:
    """检查 PDF 支持是否可用"""
    return HAS_PDF
