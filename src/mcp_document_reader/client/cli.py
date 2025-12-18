"""
Claude 客户端命令行接口

提供交互式对话和文档分析功能。
"""

import asyncio
import sys
from typing import Optional

from ..config import config
from .claude_client import DocumentReaderClaude


async def interactive_session():
    """交互式对话会话"""
    print("=" * 60)
    print("Claude 文档助手")
    print("=" * 60)
    print("命令:")
    print("  quit/exit/q  - 退出")
    print("  clear        - 清空对话历史")
    print("  model <name> - 切换模型")
    print("=" * 60)

    client = DocumentReaderClaude()

    try:
        await client.connect_mcp_server()
        print()

        while True:
            try:
                user_input = input("你: ").strip()

                if not user_input:
                    continue

                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("再见!")
                    break

                if user_input.lower() == 'clear':
                    client.clear_history()
                    continue

                if user_input.lower().startswith('model '):
                    model_name = user_input[6:].strip()
                    client.update_model(model_name)
                    continue

                print("\nClaude: ", end="")
                response = await client.chat(user_input)
                print(response)
                print()

            except KeyboardInterrupt:
                print("\n再见!")
                break

    finally:
        await client.disconnect()


async def analyze_document(file_path: str, question: Optional[str] = None):
    """
    分析指定文档

    Args:
        file_path: 文档路径
        question: 关于文档的问题（可选）
    """
    print(f"分析文档: {file_path}")
    print("=" * 60)

    client = DocumentReaderClaude()

    try:
        await client.connect_mcp_server()

        # 构建提问
        if question:
            prompt = f"请读取文档 '{file_path}' 并回答以下问题：{question}"
        else:
            prompt = f"请读取文档 '{file_path}' 并给我一个内容摘要"

        response = await client.chat(prompt)
        print(f"\nClaude: {response}")

    finally:
        await client.disconnect()


def print_usage():
    """打印使用说明"""
    print(f"""
Claude 文档助手 - 使用说明

环境变量:
    ANTHROPIC_API_KEY    Anthropic API Key（必须）
    CLAUDE_MODEL         Claude 模型名称（可选，默认: {config.claude_model}）
    CLAUDE_MAX_TOKENS    最大 Token 数（可选，默认: {config.claude_max_tokens}）

使用方法:
    python -m mcp_document_reader.client                     # 交互式对话
    python -m mcp_document_reader.client <文件路径>           # 分析指定文档
    python -m mcp_document_reader.client <文件路径> "问题"    # 针对文档提问
    python -m mcp_document_reader.client --help              # 显示帮助

示例:
    # 设置 API Key
    export ANTHROPIC_API_KEY='sk-ant-xxx'

    # 交互式对话
    python -m mcp_document_reader.client

    # 分析文档
    python -m mcp_document_reader.client ./report.pdf

    # 针对文档提问
    python -m mcp_document_reader.client ./data.xlsx "这个表格有多少行数据？"

配置文件:
    Claude 相关配置在 config.yaml 的 'claude' 部分：
    - model: 模型名称
    - max_tokens: 最大 Token 数
    - system_prompt: 系统提示词
""")


def main():
    """客户端主入口"""
    if len(sys.argv) > 1:
        if sys.argv[1] in ["--help", "-h"]:
            print_usage()
        else:
            file_path = sys.argv[1]
            question = sys.argv[2] if len(sys.argv) > 2 else None

            try:
                asyncio.run(analyze_document(file_path, question))
            except ValueError as e:
                print(f"错误: {e}")
            except Exception as e:
                print(f"错误: {e}")
                import traceback
                traceback.print_exc()
    else:
        try:
            asyncio.run(interactive_session())
        except ValueError as e:
            print(f"错误: {e}")
        except Exception as e:
            print(f"错误: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    main()
