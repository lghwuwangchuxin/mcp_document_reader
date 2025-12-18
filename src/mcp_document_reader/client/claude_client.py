"""
Claude API 集成客户端

使用 MCP 文档读取服务与 Claude 进行文档分析对话。
"""

import json
import os
import sys
from pathlib import Path
from typing import Optional, List, Dict, Any

from anthropic import Anthropic
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from ..config import config


class DocumentReaderClaude:
    """
    集成 MCP 文档读取服务的 Claude 客户端

    使用配置文件管理模型参数和系统提示词
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        初始化客户端

        Args:
            api_key: Anthropic API Key，默认从环境变量 ANTHROPIC_API_KEY 获取
        """
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError(
                "请设置 ANTHROPIC_API_KEY 环境变量或传入 api_key 参数\n"
                "export ANTHROPIC_API_KEY='your-api-key'"
            )

        self.client = Anthropic(api_key=self.api_key)
        self.model = config.claude_model
        self.max_tokens = config.claude_max_tokens
        self.system_prompt = config.claude_system_prompt
        self.mcp_session: Optional[ClientSession] = None
        self.conversation_history: List[Dict[str, Any]] = []
        self.available_tools: List[Dict[str, Any]] = []

    async def connect_mcp_server(self):
        """连接 MCP 文档读取服务"""
        # 获取服务器脚本路径
        server_script = self._get_server_script_path()

        server_params = StdioServerParameters(
            command=sys.executable,
            args=[str(server_script)],
            cwd=str(server_script.parent)
        )

        self._stdio_context = stdio_client(server_params)
        self._read, self._write = await self._stdio_context.__aenter__()

        self._session_context = ClientSession(self._read, self._write)
        self.mcp_session = await self._session_context.__aenter__()

        await self.mcp_session.initialize()

        # 获取可用工具
        tools_result = await self.mcp_session.list_tools()
        self.available_tools = [
            {
                "name": tool.name,
                "description": tool.description,
                "input_schema": tool.inputSchema
            }
            for tool in tools_result.tools
        ]

        print(f"已连接 MCP 服务，可用工具: {[t['name'] for t in self.available_tools]}")
        print(f"使用模型: {self.model}")

    def _get_server_script_path(self) -> Path:
        """获取 MCP 服务器脚本路径"""
        # 尝试多个可能的位置
        possible_paths = [
            # 作为包运行时
            Path(__file__).parent.parent / "server" / "app.py",
            # 从项目根目录运行时
            Path("mcp_document_reader.py"),
            Path("src/mcp_document_reader/server/app.py"),
        ]

        for path in possible_paths:
            if path.exists():
                return path.absolute()

        # 默认使用模块运行方式
        return Path(__file__).parent.parent

    async def disconnect(self):
        """断开 MCP 服务连接"""
        if hasattr(self, '_session_context'):
            await self._session_context.__aexit__(None, None, None)
        if hasattr(self, '_stdio_context'):
            await self._stdio_context.__aexit__(None, None, None)

    async def call_mcp_tool(self, tool_name: str, tool_input: dict) -> str:
        """
        调用 MCP 工具

        Args:
            tool_name: 工具名称
            tool_input: 工具参数

        Returns:
            工具执行结果
        """
        if not self.mcp_session:
            raise RuntimeError("MCP 服务未连接，请先调用 connect_mcp_server()")

        result = await self.mcp_session.call_tool(tool_name, tool_input)

        # 提取文本内容
        texts = []
        for content in result.content:
            if hasattr(content, 'text'):
                texts.append(content.text)

        return "\n".join(texts)

    async def chat(self, user_message: str) -> str:
        """
        与 Claude 对话，支持文档操作

        Args:
            user_message: 用户消息

        Returns:
            Claude 的回复
        """
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })

        # 转换工具格式为 Anthropic API 格式
        tools = [
            {
                "name": tool["name"],
                "description": tool["description"],
                "input_schema": tool["input_schema"]
            }
            for tool in self.available_tools
        ]

        # 调用 Claude API
        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=self.system_prompt,
            tools=tools,
            messages=self.conversation_history
        )

        # 处理响应
        assistant_content = []
        final_text = []

        for block in response.content:
            if block.type == "text":
                assistant_content.append(block)
                final_text.append(block.text)
            elif block.type == "tool_use":
                assistant_content.append(block)

                # 执行工具调用
                print(f"[调用工具] {block.name}: {json.dumps(block.input, ensure_ascii=False)}")
                tool_result = await self.call_mcp_tool(block.name, block.input)

                # 将工具调用和结果添加到对话历史
                self.conversation_history.append({
                    "role": "assistant",
                    "content": assistant_content
                })
                self.conversation_history.append({
                    "role": "user",
                    "content": [{
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": tool_result
                    }]
                })

                # 继续对话以获取最终回复
                continue_response = self.client.messages.create(
                    model=self.model,
                    max_tokens=self.max_tokens,
                    system=self.system_prompt,
                    tools=tools,
                    messages=self.conversation_history
                )

                for continue_block in continue_response.content:
                    if continue_block.type == "text":
                        final_text.append(continue_block.text)

                # 更新对话历史
                self.conversation_history.append({
                    "role": "assistant",
                    "content": continue_response.content
                })

                return "\n".join(final_text)

        # 如果没有工具调用，直接添加到历史
        if assistant_content:
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_content
            })

        return "\n".join(final_text)

    def clear_history(self):
        """清空对话历史"""
        self.conversation_history = []
        print("对话历史已清空")

    def update_model(self, model: str):
        """
        更新使用的模型

        Args:
            model: 模型名称
        """
        self.model = model
        print(f"模型已更新为: {model}")

    def update_system_prompt(self, prompt: str):
        """
        更新系统提示词

        Args:
            prompt: 新的系统提示词
        """
        self.system_prompt = prompt
        print("系统提示词已更新")
