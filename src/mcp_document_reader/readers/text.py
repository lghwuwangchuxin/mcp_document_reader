"""
文本文件读取器

处理纯文本格式文件，如 .txt, .md, .csv, .json, .xml, .html, .py 等。
"""

from pathlib import Path
from typing import Dict, List, Optional

from ..config import config
from .base import BaseDocumentReader


class TextDocumentReader(BaseDocumentReader):
    """
    文本文件读取器

    支持所有文本格式的文件，包括代码文件。
    """

    @property
    def supported_extensions(self) -> List[str]:
        """返回配置中定义的所有文本扩展名"""
        return config.text_extensions

    def read(self, page_range: Optional[str] = None) -> str:
        """
        读取文本文件内容

        Args:
            page_range: 忽略（文本文件不支持分页）

        Returns:
            文件文本内容
        """
        with open(self.file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()

    def get_metadata(self) -> Dict:
        """
        获取文本文件元数据

        Returns:
            包含行数、字符数、单词数等信息的字典
        """
        info = self.get_file_info()

        with open(self.file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            info['line_count'] = len(content.splitlines())
            info['char_count'] = len(content)
            info['word_count'] = len(content.split())

        return info
