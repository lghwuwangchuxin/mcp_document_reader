"""
Excel 文件读取器

使用 openpyxl 库读取 .xlsx/.xls 格式电子表格。
"""

from pathlib import Path
from typing import Dict, List, Optional

from ..config import config
from .base import BaseDocumentReader, UnsupportedFormatError

# 检查 openpyxl 是否可用
try:
    import openpyxl
    HAS_XLSX = True
except ImportError:
    HAS_XLSX = False


class ExcelDocumentReader(BaseDocumentReader):
    """
    Excel 文件读取器

    依赖 openpyxl 库，支持：
    - 读取多个工作表
    - 配置行列限制
    - 获取工作表信息
    """

    def __init__(self, file_path: Path):
        if not HAS_XLSX:
            raise UnsupportedFormatError(
                "Excel 支持未安装，请安装 openpyxl: pip install openpyxl"
            )
        super().__init__(file_path)

    @property
    def supported_extensions(self) -> List[str]:
        return ['.xlsx', '.xls']

    def read(self, page_range: Optional[str] = None) -> str:
        """
        读取 Excel 文件内容

        Args:
            page_range: 忽略（Excel 不支持页码范围）

        Returns:
            表格文本内容（以制表符分隔）
        """
        wb = openpyxl.load_workbook(self.file_path, data_only=True)
        content = []

        max_rows = config.excel_max_rows
        max_cols = config.excel_max_columns

        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            sheet_content = [f"工作表: {sheet_name}"]

            actual_max_rows = min(ws.max_row, max_rows)
            actual_max_cols = min(ws.max_column, max_cols)

            for row in ws.iter_rows(
                min_row=1, max_row=actual_max_rows,
                min_col=1, max_col=actual_max_cols,
                values_only=True
            ):
                row_values = []
                for cell in row:
                    row_values.append(str(cell) if cell is not None else "")
                sheet_content.append("\t".join(row_values))

            content.append("\n".join(sheet_content))

        return "\n\n".join(content)

    def get_metadata(self) -> Dict:
        """
        获取 Excel 文件元数据

        Returns:
            包含工作表数量和名称的字典
        """
        info = self.get_file_info()
        wb = openpyxl.load_workbook(self.file_path, read_only=True)
        info['sheet_count'] = len(wb.sheetnames)
        info['sheet_names'] = wb.sheetnames
        return info


def is_xlsx_available() -> bool:
    """检查 Excel 支持是否可用"""
    return HAS_XLSX
