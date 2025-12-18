"""
PowerPoint 文档读取器

使用 python-pptx 库读取 .pptx 格式演示文稿。
"""

from pathlib import Path
from typing import Dict, List, Optional

from .base import BaseDocumentReader, UnsupportedFormatError
from .pdf import PDFDocumentReader  # 复用页码解析逻辑

# 检查 python-pptx 是否可用
try:
    import pptx
    HAS_PPTX = True
except ImportError:
    HAS_PPTX = False


class PowerPointDocumentReader(BaseDocumentReader):
    """
    PowerPoint 文档读取器

    依赖 python-pptx 库，支持：
    - 提取幻灯片文本
    - 幻灯片范围选择
    - 获取幻灯片数量
    """

    def __init__(self, file_path: Path):
        if not HAS_PPTX:
            raise UnsupportedFormatError(
                "PowerPoint 支持未安装，请安装 python-pptx: pip install python-pptx"
            )
        super().__init__(file_path)

    @property
    def supported_extensions(self) -> List[str]:
        return ['.pptx']

    def read(self, page_range: Optional[str] = None) -> str:
        """
        读取 PowerPoint 文档内容

        Args:
            page_range: 幻灯片范围，如 "1-3" 或 "1,3,5"

        Returns:
            幻灯片文本内容
        """
        prs = pptx.Presentation(self.file_path)
        content = []
        total_slides = len(prs.slides)

        pages_to_read = (
            PDFDocumentReader._parse_page_range(page_range, total_slides)
            if page_range else range(total_slides)
        )

        for slide_num in pages_to_read:
            if 0 <= slide_num < total_slides:
                slide = prs.slides[slide_num]
                slide_content = []

                # 读取标题
                if slide.shapes.title and slide.shapes.title.text.strip():
                    slide_content.append(f"标题: {slide.shapes.title.text}")

                # 读取内容
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        if shape != slide.shapes.title:
                            slide_content.append(shape.text)

                if slide_content:
                    content.append(
                        f"=== 幻灯片 {slide_num + 1} ===\n" + "\n".join(slide_content)
                    )

        return "\n\n".join(content)

    def get_metadata(self) -> Dict:
        """
        获取 PowerPoint 文档元数据

        Returns:
            包含幻灯片数量的字典
        """
        info = self.get_file_info()
        prs = pptx.Presentation(self.file_path)
        info['slide_count'] = len(prs.slides)
        return info


def is_pptx_available() -> bool:
    """检查 PowerPoint 支持是否可用"""
    return HAS_PPTX
