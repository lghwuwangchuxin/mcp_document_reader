"""
文档读取器功能测试

测试各种文件格式的读取功能。
"""

import sys
from pathlib import Path

# 添加 src 目录到 Python 路径
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))

from mcp_document_reader import DocumentReaderFactory, read_document, get_document_info
from mcp_document_reader.readers import (
    TextDocumentReader,
    PDFDocumentReader,
    WordDocumentReader,
    PowerPointDocumentReader,
    ExcelDocumentReader,
    BinaryDocumentReader,
)

# 测试文件目录
TEST_FILES_DIR = Path(__file__).parent.parent / "test_files"


def test_text_reader():
    """测试文本文件读取"""
    print("\n" + "=" * 50)
    print("测试: 文本文件 (.txt)")
    print("=" * 50)

    file_path = TEST_FILES_DIR / "test.txt"
    if not file_path.exists():
        print(f"  [SKIP] 文件不存在: {file_path}")
        return False

    try:
        reader = TextDocumentReader(file_path)
        content = reader.read()
        metadata = reader.get_metadata()

        print(f"  文件: {file_path.name}")
        print(f"  行数: {metadata.get('line_count', 'N/A')}")
        print(f"  字符数: {metadata.get('char_count', 'N/A')}")
        print(f"  内容预览: {content[:100]}...")
        print("  [PASS] 文本文件读取成功")
        return True
    except Exception as e:
        print(f"  [FAIL] 错误: {e}")
        return False


def test_markdown_reader():
    """测试 Markdown 文件读取"""
    print("\n" + "=" * 50)
    print("测试: Markdown 文件 (.md)")
    print("=" * 50)

    file_path = TEST_FILES_DIR / "test.md"
    if not file_path.exists():
        print(f"  [SKIP] 文件不存在: {file_path}")
        return False

    try:
        content = read_document(str(file_path))
        info = get_document_info(str(file_path))

        print(f"  文件: {file_path.name}")
        print(f"  大小: {info.get('size', 'N/A')} 字节")
        print(f"  内容预览: {content[:100]}...")
        print("  [PASS] Markdown 文件读取成功")
        return True
    except Exception as e:
        print(f"  [FAIL] 错误: {e}")
        return False


def test_json_reader():
    """测试 JSON 文件读取"""
    print("\n" + "=" * 50)
    print("测试: JSON 文件 (.json)")
    print("=" * 50)

    file_path = TEST_FILES_DIR / "test.json"
    if not file_path.exists():
        print(f"  [SKIP] 文件不存在: {file_path}")
        return False

    try:
        content = read_document(str(file_path))

        print(f"  文件: {file_path.name}")
        print(f"  内容:\n{content}")
        print("  [PASS] JSON 文件读取成功")
        return True
    except Exception as e:
        print(f"  [FAIL] 错误: {e}")
        return False


def test_csv_reader():
    """测试 CSV 文件读取"""
    print("\n" + "=" * 50)
    print("测试: CSV 文件 (.csv)")
    print("=" * 50)

    file_path = TEST_FILES_DIR / "test.csv"
    if not file_path.exists():
        print(f"  [SKIP] 文件不存在: {file_path}")
        return False

    try:
        content = read_document(str(file_path))

        print(f"  文件: {file_path.name}")
        print(f"  内容:\n{content}")
        print("  [PASS] CSV 文件读取成功")
        return True
    except Exception as e:
        print(f"  [FAIL] 错误: {e}")
        return False


def test_pdf_reader():
    """测试 PDF 文件读取"""
    print("\n" + "=" * 50)
    print("测试: PDF 文件 (.pdf)")
    print("=" * 50)

    # 查找测试 PDF 文件
    pdf_files = list(TEST_FILES_DIR.glob("*.pdf"))
    if not pdf_files:
        # 尝试在其他位置查找
        pdf_files = list(Path.home().glob("Downloads/*.pdf"))[:1]

    if not pdf_files:
        print("  [SKIP] 未找到 PDF 测试文件")
        return None

    file_path = pdf_files[0]

    try:
        formats = DocumentReaderFactory.get_supported_formats()
        if not formats.get('pdf'):
            print("  [SKIP] PDF 支持未安装")
            return None

        reader = PDFDocumentReader(file_path)
        content = reader.read(page_range="1")
        metadata = reader.get_metadata()

        print(f"  文件: {file_path.name}")
        print(f"  页数: {metadata.get('page_count', 'N/A')}")
        print(f"  内容预览: {content[:200]}...")
        print("  [PASS] PDF 文件读取成功")
        return True
    except Exception as e:
        print(f"  [FAIL] 错误: {e}")
        return False


def test_docx_reader():
    """测试 Word 文件读取"""
    print("\n" + "=" * 50)
    print("测试: Word 文件 (.docx)")
    print("=" * 50)

    docx_files = list(TEST_FILES_DIR.glob("*.docx"))
    if not docx_files:
        docx_files = list(Path.home().glob("Downloads/*.docx"))[:1]

    if not docx_files:
        print("  [SKIP] 未找到 DOCX 测试文件")
        return None

    file_path = docx_files[0]

    try:
        formats = DocumentReaderFactory.get_supported_formats()
        if not formats.get('docx'):
            print("  [SKIP] Word 支持未安装")
            return None

        reader = WordDocumentReader(file_path)
        content = reader.read()
        metadata = reader.get_metadata()

        print(f"  文件: {file_path.name}")
        print(f"  段落数: {metadata.get('paragraph_count', 'N/A')}")
        print(f"  表格数: {metadata.get('table_count', 'N/A')}")
        print(f"  内容预览: {content[:200]}...")
        print("  [PASS] Word 文件读取成功")
        return True
    except Exception as e:
        print(f"  [FAIL] 错误: {e}")
        return False


def test_pptx_reader():
    """测试 PowerPoint 文件读取"""
    print("\n" + "=" * 50)
    print("测试: PowerPoint 文件 (.pptx)")
    print("=" * 50)

    pptx_files = list(TEST_FILES_DIR.glob("*.pptx"))
    if not pptx_files:
        pptx_files = list(Path.home().glob("Downloads/*.pptx"))[:1]

    if not pptx_files:
        print("  [SKIP] 未找到 PPTX 测试文件")
        return None

    file_path = pptx_files[0]

    try:
        formats = DocumentReaderFactory.get_supported_formats()
        if not formats.get('pptx'):
            print("  [SKIP] PowerPoint 支持未安装")
            return None

        reader = PowerPointDocumentReader(file_path)
        content = reader.read()
        metadata = reader.get_metadata()

        print(f"  文件: {file_path.name}")
        print(f"  幻灯片数: {metadata.get('slide_count', 'N/A')}")
        print(f"  内容预览: {content[:200]}...")
        print("  [PASS] PowerPoint 文件读取成功")
        return True
    except Exception as e:
        print(f"  [FAIL] 错误: {e}")
        return False


def test_xlsx_reader():
    """测试 Excel 文件读取"""
    print("\n" + "=" * 50)
    print("测试: Excel 文件 (.xlsx)")
    print("=" * 50)

    xlsx_files = list(TEST_FILES_DIR.glob("*.xlsx"))
    if not xlsx_files:
        xlsx_files = list(Path.home().glob("Downloads/*.xlsx"))[:1]

    if not xlsx_files:
        print("  [SKIP] 未找到 XLSX 测试文件")
        return None

    file_path = xlsx_files[0]

    try:
        formats = DocumentReaderFactory.get_supported_formats()
        if not formats.get('xlsx'):
            print("  [SKIP] Excel 支持未安装")
            return None

        reader = ExcelDocumentReader(file_path)
        content = reader.read()
        metadata = reader.get_metadata()

        print(f"  文件: {file_path.name}")
        print(f"  工作表数: {metadata.get('sheet_count', 'N/A')}")
        print(f"  工作表名: {metadata.get('sheet_names', 'N/A')}")
        print(f"  内容预览: {content[:200]}...")
        print("  [PASS] Excel 文件读取成功")
        return True
    except Exception as e:
        print(f"  [FAIL] 错误: {e}")
        return False


def test_factory():
    """测试工厂模式"""
    print("\n" + "=" * 50)
    print("测试: DocumentReaderFactory")
    print("=" * 50)

    try:
        # 测试支持的格式
        formats = DocumentReaderFactory.get_supported_formats()
        print(f"  支持的格式: {formats}")

        # 测试文件类型检测
        txt_file = TEST_FILES_DIR / "test.txt"
        if txt_file.exists():
            reader = DocumentReaderFactory.create(txt_file)
            print(f"  .txt 使用读取器: {type(reader).__name__}")

        print("  [PASS] 工厂模式测试成功")
        return True
    except Exception as e:
        print(f"  [FAIL] 错误: {e}")
        return False


def run_all_tests():
    """运行所有测试"""
    print("\n" + "#" * 60)
    print("  MCP Document Reader 文件读取功能测试")
    print("#" * 60)

    results = {
        "passed": 0,
        "failed": 0,
        "skipped": 0
    }

    tests = [
        ("文本文件 (.txt)", test_text_reader),
        ("Markdown (.md)", test_markdown_reader),
        ("JSON (.json)", test_json_reader),
        ("CSV (.csv)", test_csv_reader),
        ("PDF (.pdf)", test_pdf_reader),
        ("Word (.docx)", test_docx_reader),
        ("PowerPoint (.pptx)", test_pptx_reader),
        ("Excel (.xlsx)", test_xlsx_reader),
        ("工厂模式", test_factory),
    ]

    for name, test_func in tests:
        result = test_func()
        if result is True:
            results["passed"] += 1
        elif result is False:
            results["failed"] += 1
        else:
            results["skipped"] += 1

    # 打印汇总
    print("\n" + "#" * 60)
    print("  测试结果汇总")
    print("#" * 60)
    print(f"  通过: {results['passed']}")
    print(f"  失败: {results['failed']}")
    print(f"  跳过: {results['skipped']}")
    print("#" * 60)

    return results["failed"] == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
