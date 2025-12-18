"""
包结构测试

验证重构后的包结构正常工作。
"""

import sys
from pathlib import Path

# 添加 src 目录到 Python 路径
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))


def test_config_import():
    """测试配置模块导入"""
    from mcp_document_reader.config import Config, config

    assert Config is not None
    assert config is not None
    print("配置模块导入成功")

    # 测试配置属性
    assert config.server_name == "document-reader"
    assert config.server_version == "1.0.0"
    print(f"  服务名称: {config.server_name}")
    print(f"  版本: {config.server_version}")


def test_readers_import():
    """测试读取器模块导入"""
    from mcp_document_reader.readers import (
        BaseDocumentReader,
        TextDocumentReader,
        PDFDocumentReader,
        WordDocumentReader,
        PowerPointDocumentReader,
        ExcelDocumentReader,
        BinaryDocumentReader,
        DocumentReaderFactory,
        read_document,
        get_document_info,
        DocumentReadError,
        UnsupportedFormatError,
    )

    assert BaseDocumentReader is not None
    assert TextDocumentReader is not None
    assert DocumentReaderFactory is not None
    print("读取器模块导入成功")

    # 测试工厂方法
    formats = DocumentReaderFactory.get_supported_formats()
    print(f"  支持的格式: {formats}")


def test_server_import():
    """测试服务器模块导入"""
    from mcp_document_reader.server import (
        get_tools,
        handle_tool_call,
        run_stdio,
        run_sse,
        create_sse_app,
        main,
    )

    assert get_tools is not None
    assert handle_tool_call is not None
    print("服务器模块导入成功")

    # 测试工具列表
    tools = get_tools()
    tool_names = [t.name for t in tools]
    print(f"  可用工具: {tool_names}")


def test_client_import():
    """测试客户端模块导入"""
    from mcp_document_reader.client import (
        DocumentReaderClaude,
        interactive_session,
        analyze_document,
        main,
    )

    assert DocumentReaderClaude is not None
    print("客户端模块导入成功")


def test_main_package_import():
    """测试主包导入"""
    from mcp_document_reader import (
        __version__,
        Config,
        config,
        BaseDocumentReader,
        DocumentReaderFactory,
        read_document,
        get_document_info,
    )

    assert __version__ == "1.0.0"
    print(f"主包导入成功，版本: {__version__}")


def test_text_reader():
    """测试文本文件读取"""
    from mcp_document_reader.readers import TextDocumentReader

    # 读取自身作为测试
    test_file = Path(__file__)
    reader = TextDocumentReader(test_file)

    content = reader.read()
    assert "test_text_reader" in content
    print(f"文本读取器测试成功，读取 {len(content)} 字符")

    metadata = reader.get_metadata()
    assert 'line_count' in metadata
    assert 'char_count' in metadata
    print(f"  文件行数: {metadata['line_count']}")


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("MCP Document Reader 包结构测试")
    print("=" * 60)

    tests = [
        ("配置模块", test_config_import),
        ("读取器模块", test_readers_import),
        ("服务器模块", test_server_import),
        ("客户端模块", test_client_import),
        ("主包导入", test_main_package_import),
        ("文本读取器", test_text_reader),
    ]

    passed = 0
    failed = 0

    for name, test_func in tests:
        print(f"\n测试 {name}...")
        try:
            test_func()
            print(f"  [PASS] {name}")
            passed += 1
        except Exception as e:
            print(f"  [FAIL] {name}: {e}")
            failed += 1

    print("\n" + "=" * 60)
    print(f"测试结果: {passed} 通过, {failed} 失败")
    print("=" * 60)

    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
