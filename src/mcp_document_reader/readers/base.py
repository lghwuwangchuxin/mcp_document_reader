"""
文档读取器基类

定义所有文档读取器的抽象接口（策略接口）。
"""

import mimetypes
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, List, Optional

from ..config import config


class DocumentReadError(Exception):
    """文档读取错误"""
    pass


class UnsupportedFormatError(DocumentReadError):
    """不支持的文档格式"""
    pass


class BaseDocumentReader(ABC):
    """
    文档读取器基类（策略接口）

    使用模板方法模式定义读取流程。
    所有具体读取器必须继承此类并实现抽象方法。

    Attributes:
        file_path: 要读取的文件路径

    Example:
        class MyReader(BaseDocumentReader):
            @property
            def supported_extensions(self) -> List[str]:
                return ['.myext']

            def read(self, page_range=None) -> str:
                # 实现读取逻辑
                pass

            def get_metadata(self) -> Dict:
                return self.get_file_info()
    """

    def __init__(self, file_path: Path):
        """
        初始化读取器

        Args:
            file_path: 要读取的文件路径

        Raises:
            FileNotFoundError: 文件不存在
            DocumentReadError: 文件验证失败
        """
        self.file_path = file_path
        self._validate_file()

    def _validate_file(self) -> None:
        """验证文件是否可读取"""
        if not self.file_path.exists():
            raise FileNotFoundError(f"文件 '{self.file_path}' 不存在")

        if not self.file_path.is_file():
            raise DocumentReadError(f"'{self.file_path}' 不是文件")

        if self.file_path.stat().st_size > config.max_file_size:
            size_mb = self.file_path.stat().st_size / 1024 / 1024
            max_mb = config.max_file_size / 1024 / 1024
            raise DocumentReadError(f"文件太大 ({size_mb:.1f}MB)，最大支持 {max_mb:.1f}MB")

    @property
    @abstractmethod
    def supported_extensions(self) -> List[str]:
        """
        支持的文件扩展名列表

        Returns:
            扩展名列表，如 ['.pdf', '.PDF']
        """
        pass

    @abstractmethod
    def read(self, page_range: Optional[str] = None) -> str:
        """
        读取文档内容

        Args:
            page_range: 页码范围（仅适用于分页文档），如 "1-3" 或 "1,3,5"

        Returns:
            文档文本内容
        """
        pass

    @abstractmethod
    def get_metadata(self) -> Dict:
        """
        获取文档元数据

        Returns:
            包含文件信息的字典
        """
        pass

    def get_file_info(self) -> Dict:
        """
        获取基本文件信息

        Returns:
            包含文件基本信息的字典
        """
        stat = self.file_path.stat()
        mime_type, _ = mimetypes.guess_type(str(self.file_path))

        return {
            'name': self.file_path.name,
            'path': str(self.file_path.absolute()),
            'size': stat.st_size,
            'size_kb': stat.st_size / 1024,
            'mime_type': mime_type or '未知',
            'file_type': self._get_file_type_description(),
            'created_time': stat.st_ctime,
            'modified_time': stat.st_mtime,
            'accessed_time': stat.st_atime,
        }

    def _get_file_type_description(self) -> str:
        """获取文件类型描述"""
        ext = self.file_path.suffix.lower()
        descriptions = config.file_type_descriptions
        return descriptions.get(ext, '未知类型')
