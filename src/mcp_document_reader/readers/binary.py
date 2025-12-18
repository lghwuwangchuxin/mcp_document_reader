"""
二进制文件读取器

作为 fallback 读取器处理未知或二进制格式文件。
"""

import mimetypes
from pathlib import Path
from typing import Dict, List, Optional

from .base import BaseDocumentReader


class BinaryDocumentReader(BaseDocumentReader):
    """
    二进制文件读取器（fallback）

    当文件类型无法识别时使用此读取器，
    尝试以文本方式读取，失败则返回文件基本信息。
    """

    @property
    def supported_extensions(self) -> List[str]:
        """支持所有扩展名（通配符）"""
        return ['*']

    def read(self, page_range: Optional[str] = None) -> str:
        """
        读取二进制文件内容

        Args:
            page_range: 忽略（二进制文件不支持分页）

        Returns:
            文件内容或二进制文件描述信息
        """
        # 尝试作为文本读取
        try:
            with open(self.file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        except Exception:
            mime_type, _ = mimetypes.guess_type(str(self.file_path))
            return (
                f"[二进制文件，无法直接读取]\n"
                f"文件类型: {mime_type or '未知'}\n"
                f"大小: {self.file_path.stat().st_size} 字节"
            )

    def get_metadata(self) -> Dict:
        """
        获取二进制文件元数据

        Returns:
            基本文件信息字典
        """
        return self.get_file_info()
