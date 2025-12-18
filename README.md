# MCP Document Reader

基于 MCP (Model Context Protocol) 的多格式文档读取服务，支持与 Claude 集成。

## 功能特性

- **多格式支持**: txt, md, pdf, docx, pptx, xlsx, csv, json, xml, html
- **MCP 标准协议**: 兼容所有支持 MCP 的 AI 客户端
- **双传输模式**: 支持 stdio（Claude Desktop）和 SSE（Claude Code/Web）
- **Claude 集成**: 提供开箱即用的 Claude API 集成客户端
- **灵活配置**: 支持配置文件和环境变量，参数可自定义
- **设计模式**: 采用策略模式、工厂模式、单例模式，易于扩展
- **标准包结构**: 按包名和类名组织代码，便于维护和开发

## 运行环境要求

### 系统要求

| 项目 | 最低要求 | 推荐版本 |
|------|----------|----------|
| **操作系统** | Windows 10 / macOS 10.15 / Ubuntu 18.04 | Windows 11 / macOS 13+ / Ubuntu 22.04 |
| **Python** | 3.10+ | 3.12 |
| **内存** | 512MB | 2GB+ |
| **磁盘空间** | 100MB | 500MB |

### Python 版本兼容性

| Python 版本 | 支持状态 | 备注 |
|-------------|----------|------|
| 3.9 及以下 | ❌ 不支持 | 缺少必要的类型提示特性 |
| 3.10 | ✅ 支持 | 最低支持版本 |
| 3.11 | ✅ 支持 | 推荐 |
| 3.12 | ✅ 支持 | 推荐（开发测试版本） |
| 3.13+ | ⚠️ 未测试 | 理论上兼容 |

### 依赖库版本

#### 核心依赖

| 依赖库 | 最低版本 | 说明 |
|--------|----------|------|
| mcp | 1.0.0 | MCP 协议实现 |
| anyio | 4.0.0 | 异步 I/O |
| starlette | 0.27.0 | ASGI 框架（SSE 模式） |
| uvicorn | 0.23.0 | ASGI 服务器 |
| PyYAML | 6.0 | 配置文件解析 |

#### 可选依赖

| 依赖库 | 版本 | 功能 |
|--------|------|------|
| PyPDF2 | 3.0.0+ | PDF 文档读取 |
| python-docx | 0.8.11+ | Word 文档读取 |
| python-pptx | 0.6.21+ | PowerPoint 读取 |
| openpyxl | 3.1.0+ | Excel 文档读取 |
| anthropic | 0.18.0+ | Claude API 客户端 |

### 检查运行环境

```bash
# 检查 Python 版本
python --version

# 检查已安装的依赖
pip list | grep -E "mcp|anyio|starlette|uvicorn|PyYAML|PyPDF2|python-docx|python-pptx|openpyxl|anthropic"

# 验证包安装
python -c "from mcp_document_reader import __version__; print(f'版本: {__version__}')"

# 检查文档格式支持
python -c "from mcp_document_reader import DocumentReaderFactory; print(DocumentReaderFactory.get_supported_formats())"
```

## 架构设计

本项目采用清晰的分层架构和多种设计模式：

```
┌─────────────────────────────────────────────────────────────┐
│                    Claude (Desktop/Code/Web)                 │
└─────────────────────────────┬───────────────────────────────┘
                              │
                   ┌──────────┴──────────┐
                   │                     │
              stdio (Desktop)      SSE (Code/Web)
                   │                     │
                   └──────────┬──────────┘
                              │
              ┌───────────────▼───────────────┐
              │      mcp_document_reader      │
              │          server 模块           │
              └───────────────┬───────────────┘
                              │
              ┌───────────────▼───────────────┐
              │   DocumentReaderFactory       │
              │        (工厂模式)              │
              └───────────────┬───────────────┘
                              │
        ┌─────────┬─────────┬─┴───┬─────────┬─────────┐
        │         │         │     │         │         │
   ┌────▼───┐ ┌───▼───┐ ┌───▼──┐ ┌▼────┐ ┌──▼───┐ ┌───▼────┐
   │  Text  │ │  PDF  │ │ Word │ │PPTX │ │Excel │ │ Binary │
   │ Reader │ │Reader │ │Reader│ │Readr│ │Reader│ │ Reader │
   └────────┘ └───────┘ └──────┘ └─────┘ └──────┘ └────────┘
```

### 使用的设计模式

| 设计模式 | 模块 | 说明 |
|----------|------|------|
| **单例模式** | `config` | 全局唯一配置实例，支持环境变量覆盖 |
| **策略模式** | `readers` | 每种文档类型是一个读取策略，统一接口 |
| **工厂模式** | `readers` | 根据文件扩展名自动创建对应读取器 |
| **模板方法** | `readers` | 基类定义通用流程，子类实现具体读取 |

## 目录结构

```
mcp_document_reader/
├── pyproject.toml              # 项目配置和依赖管理
├── requirements.txt            # Python 依赖（兼容旧版）
├── README.md                   # 使用说明
├── tests/                      # 测试目录
│   ├── __init__.py
│   ├── test_package.py         # 包结构测试
│   └── test_readers.py         # 读取器功能测试
├── test_files/                 # 测试文件目录
└── src/
    └── mcp_document_reader/    # 主包
        ├── __init__.py         # 包入口，导出主要接口
        ├── __main__.py         # python -m 入口
        ├── config/             # 配置模块
        │   ├── __init__.py
        │   ├── settings.py     # 配置管理类（单例模式）
        │   └── config.yaml     # 默认配置文件
        ├── readers/            # 读取器模块
        ├── server/             # MCP 服务器模块
        └── client/             # Claude 客户端模块
```

## 安装

### 方式一：使用 pip 安装（推荐）

```bash
# 安装基础包
pip install -e .

# 安装所有文档格式支持
pip install -e ".[all]"

# 按需安装
pip install -e ".[pdf]"      # PDF 支持
pip install -e ".[docx]"     # Word 支持
pip install -e ".[xlsx]"     # Excel 支持
pip install -e ".[claude]"   # Claude 客户端支持
```

### 方式二：使用 requirements.txt

```bash
# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# 安装所有依赖
pip install -r requirements.txt
```

### 验证安装

```bash
# 检查命令行工具
mcp-document-reader --help

# 检查模块导入
python -c "from mcp_document_reader import config, DocumentReaderFactory; print('安装成功')"

# 运行测试
python tests/test_package.py
python tests/test_readers.py
```

## 配置文件

配置文件位于包内 `src/mcp_document_reader/config/config.yaml`，支持自定义覆盖。

### 配置文件搜索优先级

1. **环境变量指定**: `MCP_CONFIG_PATH` 环境变量指定的路径
2. **用户目录**: `~/.mcp_document_reader/config.yaml`
3. **包内默认**: `src/mcp_document_reader/config/config.yaml`（始终存在）

### 配置示例

```yaml
# 服务器配置
server:
  name: "document-reader"
  version: "1.0.0"
  transport:
    default: "stdio"  # stdio 或 sse
    sse:
      host: "0.0.0.0"
      port: 8000

# 日志配置
logging:
  level: "INFO"

# 文档处理配置
document:
  max_file_size: 10485760      # 10MB
  default_max_length: 10000    # 字符
  max_list_files: 50
  excel:
    max_rows: 100
    max_columns: 20

# Claude 客户端配置
claude:
  model: "claude-sonnet-4-20250514"
  max_tokens: 4096
  system_prompt: |
    你是一个智能文档助手...
```

### 环境变量覆盖

配置支持环境变量覆盖，优先级：环境变量 > 配置文件 > 默认值

| 环境变量 | 说明 |
|----------|------|
| `MCP_CONFIG_PATH` | 自定义配置文件路径 |
| `MCP_SSE_HOST` | SSE 服务监听地址 |
| `MCP_SSE_PORT` | SSE 服务监听端口 |
| `MCP_LOG_LEVEL` | 日志级别 (DEBUG/INFO/WARNING/ERROR) |
| `CLAUDE_MODEL` | Claude 模型名称 |
| `CLAUDE_MAX_TOKENS` | 最大 Token 数 |
| `ANTHROPIC_API_KEY` | Anthropic API Key |

## 使用方法

### 方式一：命令行工具

```bash
# 启动 MCP 服务器（stdio 模式，用于 Claude Desktop）
mcp-document-reader

# 启动 SSE 模式
mcp-document-reader --transport sse --port 8000

# 启动 Claude 客户端
mcp-doc-client

# 分析指定文档
mcp-doc-client ./document.pdf "总结这份文档"
```

### 方式二：作为 Python 模块运行

```bash
# 启动 MCP 服务器
python -m mcp_document_reader

# 启动 SSE 模式
python -m mcp_document_reader --transport sse

# 启动客户端
python -m mcp_document_reader.client
```

### 方式三：与 Claude Desktop 集成（stdio 模式）

编辑配置文件：

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "document-reader": {
      "command": "mcp-document-reader"
    }
  }
}
```

或指定 Python 路径：

```json
{
  "mcpServers": {
    "document-reader": {
      "command": "python",
      "args": ["-m", "mcp_document_reader"]
    }
  }
}
```

### 方式四：与 Claude Code 集成（SSE 模式）

**步骤 1：启动 SSE 服务**

```bash
mcp-document-reader --transport sse --port 8000
```

**步骤 2：配置 Claude Code**

在项目根目录创建或编辑 `.claude/settings.json`：

```json
{
  "mcpServers": {
    "document-reader": {
      "url": "http://localhost:8000/sse"
    }
  }
}
```

**健康检查**

```bash
curl http://localhost:8000/health
```

### 方式五：编程调用

```python
# 使用读取器模块
from mcp_document_reader import DocumentReaderFactory, read_document
from pathlib import Path

# 便捷函数
content = read_document("./document.pdf", page_range="1-5")

# 工厂模式
reader = DocumentReaderFactory.create(Path("./document.xlsx"))
content = reader.read()
metadata = reader.get_metadata()

# Claude 客户端
from mcp_document_reader.client import DocumentReaderClaude

async def main():
    client = DocumentReaderClaude()
    await client.connect_mcp_server()
    response = await client.chat("请读取 report.pdf 并总结内容")
    await client.disconnect()
```

## Claude 集成调试指南

### 调试流程概览

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Claude 集成调试流程                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  1. 环境检查 ──► 2. 服务启动 ──► 3. 连接测试 ──► 4. 功能验证        │
│       │              │              │              │                │
│       ▼              ▼              ▼              ▼                │
│  [Python/依赖]   [MCP服务]      [健康检查]      [工具调用]           │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

### 步骤 1：环境检查

```bash
# 1.1 检查 Python 版本
python --version
# 要求: Python 3.10+

# 1.2 检查依赖安装
pip list | grep -E "mcp|anthropic"

# 1.3 检查 API Key
echo $ANTHROPIC_API_KEY
# 如果为空，设置:
export ANTHROPIC_API_KEY='sk-ant-xxx'

# 1.4 验证包安装
python -c "
from mcp_document_reader import config, DocumentReaderFactory
from mcp_document_reader.client import DocumentReaderClaude
print('✓ 包导入成功')
print(f'✓ 服务名: {config.server_name}')
print(f'✓ 支持格式: {DocumentReaderFactory.get_supported_formats()}')
"
```

### 步骤 2：启动 MCP 服务

#### 2.1 stdio 模式（Claude Desktop）

```bash
# 直接运行测试服务是否正常
mcp-document-reader

# 输出应显示:
# MCP 文档读取服务 v1.0.0
# ==================================================
# 传输模式: STDIO
# ...
# 服务运行中（stdio 模式）...
```

#### 2.2 SSE 模式（Claude Code）

```bash
# 启动 SSE 服务
mcp-document-reader --transport sse --port 8000

# 在另一个终端验证
curl http://localhost:8000/health

# 预期输出:
# {"status":"ok","service":"document-reader","version":"1.0.0",...}
```

### 步骤 3：连接测试

#### 3.1 测试 SSE 端点

```bash
# 测试 SSE 连接（会持续等待）
curl -N http://localhost:8000/sse

# 测试消息端点
curl -X POST http://localhost:8000/messages/ \
  -H "Content-Type: application/json" \
  -d '{"test": "message"}'
```

#### 3.2 测试 MCP 工具列表

```python
# test_mcp_connection.py
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_connection():
    server_params = StdioServerParameters(
        command="mcp-document-reader",
        args=[]
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 获取工具列表
            tools = await session.list_tools()
            print("可用工具:")
            for tool in tools.tools:
                print(f"  - {tool.name}: {tool.description}")

asyncio.run(test_connection())
```

### 步骤 4：功能验证

#### 4.1 测试文档读取

```python
# test_read_document.py
import asyncio
from mcp_document_reader.client import DocumentReaderClaude

async def test_read():
    client = DocumentReaderClaude()

    try:
        await client.connect_mcp_server()
        print("✓ MCP 连接成功")

        # 测试工具调用
        result = await client.call_mcp_tool(
            "read_document",
            {"file_path": "./test_files/test.txt"}
        )
        print(f"✓ 文档读取成功:\n{result[:200]}...")

    finally:
        await client.disconnect()

asyncio.run(test_read())
```

#### 4.2 测试 Claude 对话

```python
# test_claude_chat.py
import asyncio
from mcp_document_reader.client import DocumentReaderClaude

async def test_chat():
    client = DocumentReaderClaude()

    try:
        await client.connect_mcp_server()
        print("✓ 连接成功")
        print(f"✓ 模型: {client.model}")
        print(f"✓ 可用工具: {[t['name'] for t in client.available_tools]}")

        # 测试对话
        response = await client.chat("列出当前目录的文档文件")
        print(f"\nClaude 响应:\n{response}")

    finally:
        await client.disconnect()

asyncio.run(test_chat())
```

### 常见问题排查

#### 问题 1：MCP 服务无法启动

```bash
# 检查端口占用
lsof -i :8000

# 使用其他端口
mcp-document-reader --transport sse --port 9000

# 查看详细日志
MCP_LOG_LEVEL=DEBUG mcp-document-reader --transport sse
```

#### 问题 2：Claude API 调用失败

```bash
# 检查 API Key
python -c "
import os
key = os.environ.get('ANTHROPIC_API_KEY', '')
if not key:
    print('❌ ANTHROPIC_API_KEY 未设置')
elif not key.startswith('sk-ant-'):
    print('⚠️ API Key 格式可能不正确')
else:
    print(f'✓ API Key 已设置: {key[:20]}...')
"

# 测试 API 连接
python -c "
from anthropic import Anthropic
client = Anthropic()
response = client.messages.create(
    model='claude-sonnet-4-20250514',
    max_tokens=100,
    messages=[{'role': 'user', 'content': 'Hello'}]
)
print(f'✓ API 连接成功: {response.content[0].text[:50]}...')
"
```

#### 问题 3：工具调用失败

```bash
# 开启调试日志
MCP_LOG_LEVEL=DEBUG python -m mcp_document_reader.client

# 检查工具是否正确注册
python -c "
from mcp_document_reader.server import get_tools
tools = get_tools()
for t in tools:
    print(f'{t.name}: {t.description[:50]}...')
"
```

#### 问题 4：文档读取失败

```bash
# 检查文件是否存在
ls -la ./document.pdf

# 检查文件权限
stat ./document.pdf

# 测试直接读取
python -c "
from mcp_document_reader import read_document
content = read_document('./document.pdf')
print(f'读取成功: {len(content)} 字符')
"
```

### 调试日志级别

```bash
# 设置不同日志级别
MCP_LOG_LEVEL=DEBUG mcp-document-reader   # 详细调试信息
MCP_LOG_LEVEL=INFO mcp-document-reader    # 一般信息（默认）
MCP_LOG_LEVEL=WARNING mcp-document-reader # 仅警告和错误
MCP_LOG_LEVEL=ERROR mcp-document-reader   # 仅错误
```

### MCP Inspector 调试

MCP Inspector 是官方提供的可视化调试工具，可用于测试和调试 MCP 服务器。

#### 安装 MCP Inspector

```bash
# 使用 npx 直接运行（推荐，无需安装）
npx @modelcontextprotocol/inspector

# 或全局安装
npm install -g @modelcontextprotocol/inspector
mcp-inspector
```

#### 使用 MCP Inspector 调试本服务

**方式 1：调试 stdio 模式**

```bash
# 启动 Inspector 并连接到 stdio 服务
npx @modelcontextprotocol/inspector \
  /Users/liuguanghu/PythonPorject/mcp_document_reader/.venv/bin/python \
  -m mcp_document_reader
```

**方式 2：使用环境变量**

```bash
# 如果需要传递环境变量
npx @modelcontextprotocol/inspector \
  --env MCP_LOG_LEVEL=DEBUG \
  /Users/liuguanghu/PythonPorject/mcp_document_reader/.venv/bin/python \
  -m mcp_document_reader
```

**方式 3：调试 SSE 模式**

```bash
# 终端 1：启动 SSE 服务
mcp-document-reader --transport sse --port 8000

# 终端 2：使用 Inspector 连接 SSE
npx @modelcontextprotocol/inspector --url http://localhost:8000/sse
```

#### Inspector 功能说明

启动后，在浏览器中打开 Inspector 界面（默认 http://localhost:5173）：

| 功能 | 说明 |
|------|------|
| **Tools** | 查看所有可用工具，可直接调用测试 |
| **Resources** | 查看服务器提供的资源 |
| **Prompts** | 查看预定义的提示模板 |
| **Logs** | 实时查看服务器日志 |
| **Messages** | 查看 MCP 协议消息交互 |

#### Inspector 调试示例

```
┌─────────────────────────────────────────────────────────────┐
│  MCP Inspector                               http://localhost:5173  │
├─────────────────────────────────────────────────────────────┤
│  Server: document-reader v1.0.0                              │
│  Status: ● Connected                                         │
├─────────────────────────────────────────────────────────────┤
│  Tools (3)                                                   │
│  ├── read_document      读取文档内容                          │
│  ├── list_documents     列出目录文档                          │
│  └── get_document_info  获取文档信息                          │
├─────────────────────────────────────────────────────────────┤
│  Test Tool Call:                                             │
│  Tool: read_document                                         │
│  Parameters:                                                 │
│    file_path: ./test_files/test.txt                         │
│    max_length: 1000                                          │
│  [Execute]                                                   │
└─────────────────────────────────────────────────────────────┘
```

#### 常用调试场景

**1. 测试工具是否正确注册**

```bash
# 启动 Inspector 后，在 Tools 标签页查看
# 应该显示: read_document, list_documents, get_document_info
```

**2. 测试文档读取功能**

```bash
# 在 Inspector 中调用 read_document 工具
# Tool: read_document
# Parameters: {"file_path": "./test_files/test.txt"}
```

**3. 查看协议消息**

```bash
# 在 Messages 标签页可以看到完整的 MCP 协议交互
# 包括: initialize, tools/list, tools/call 等消息
```

**4. 排查连接问题**

```bash
# 如果连接失败，检查:
# 1. 服务器是否正常启动
# 2. Python 路径是否正确
# 3. 依赖是否完整安装

# 开启详细日志
MCP_LOG_LEVEL=DEBUG npx @modelcontextprotocol/inspector \
  /Users/liuguanghu/PythonPorject/mcp_document_reader/.venv/bin/python \
  -m mcp_document_reader
```

### 完整调试脚本

```bash
#!/bin/bash
# debug_claude_integration.sh

echo "======================================"
echo "Claude 集成调试脚本"
echo "======================================"

# 1. 环境检查
echo -e "\n[1/5] 检查环境..."
python --version
pip show mcp anthropic 2>/dev/null | grep -E "Name|Version"

# 2. API Key 检查
echo -e "\n[2/5] 检查 API Key..."
if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo "❌ ANTHROPIC_API_KEY 未设置"
    exit 1
else
    echo "✓ ANTHROPIC_API_KEY 已设置"
fi

# 3. 包导入检查
echo -e "\n[3/5] 检查包导入..."
python -c "
from mcp_document_reader import config, DocumentReaderFactory
print(f'✓ 服务: {config.server_name} v{config.server_version}')
print(f'✓ 格式: {DocumentReaderFactory.get_supported_formats()}')
"

# 4. 启动服务测试
echo -e "\n[4/5] 启动 SSE 服务..."
mcp-document-reader --transport sse --port 8000 &
SERVER_PID=$!
sleep 3

# 5. 健康检查
echo -e "\n[5/5] 健康检查..."
curl -s http://localhost:8000/health | python -m json.tool

# 清理
kill $SERVER_PID 2>/dev/null
echo -e "\n======================================"
echo "调试完成"
echo "======================================"
```

## 可用工具

MCP 服务提供以下工具：

### 1. read_document

读取文档内容。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| file_path | string | 是 | 文档路径 |
| max_length | integer | 否 | 最大返回字符数，默认 10000 |
| page_range | string | 否 | 页码范围，如 "1-3" 或 "1,3,5"（仅 PDF/PPTX） |

### 2. list_documents

列出目录中的文档文件。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| directory_path | string | 否 | 目录路径，默认当前目录 |
| extensions | string | 否 | 文件扩展名过滤 |
| recursive | boolean | 否 | 是否递归搜索子目录 |

### 3. get_document_info

获取文档元数据信息。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| file_path | string | 是 | 文档路径 |

## 支持的文档格式

| 格式 | 扩展名 | 依赖库 | 安装命令 |
|------|--------|--------|----------|
| 纯文本 | .txt | - | 内置支持 |
| Markdown | .md | - | 内置支持 |
| CSV | .csv | - | 内置支持 |
| JSON | .json | - | 内置支持 |
| XML | .xml | - | 内置支持 |
| HTML | .html, .htm | - | 内置支持 |
| PDF | .pdf | PyPDF2 | `pip install ".[pdf]"` |
| Word | .docx | python-docx | `pip install ".[docx]"` |
| PowerPoint | .pptx | python-pptx | `pip install ".[pptx]"` |
| Excel | .xlsx, .xls | openpyxl | `pip install ".[xlsx]"` |

## 开发说明

### 添加新的文档格式支持

使用策略模式，只需三步：

**1. 创建新的读取器类**

在 `src/mcp_document_reader/readers/` 下创建新文件：

```python
# newformat.py
from .base import BaseDocumentReader

class NewFormatReader(BaseDocumentReader):
    @property
    def supported_extensions(self) -> List[str]:
        return ['.newext']

    def read(self, page_range=None) -> str:
        # 实现读取逻辑
        pass

    def get_metadata(self) -> Dict:
        info = self.get_file_info()
        # 添加格式特定信息
        return info
```

**2. 在 factory.py 中注册**

```python
if HAS_NEW_FORMAT:
    DocumentReaderFactory.register(['.newext'], NewFormatReader)
```

**3. 在 __init__.py 中导出**

```python
from .newformat import NewFormatReader
```

### 运行测试

```bash
# 包结构测试
python tests/test_package.py

# 读取器功能测试
python tests/test_readers.py

# 模块导入测试
python -c "from mcp_document_reader import config, DocumentReaderFactory; print('OK')"

# SSE 服务测试
mcp-document-reader --transport sse &
curl http://localhost:8000/health
```

## 常见问题

### Q: 如何查看服务是否正常运行？

```bash
mcp-document-reader --help
```

### Q: PDF 文档读取失败？

```bash
pip install ".[pdf]"
```

### Q: Claude API 调用失败？

检查 API Key：
```bash
echo $ANTHROPIC_API_KEY
```

### Q: 如何切换 Claude 模型？

方式 1：修改 `config.yaml`
```yaml
claude:
  model: "claude-opus-4-20250514"
```

方式 2：使用环境变量
```bash
CLAUDE_MODEL=claude-opus-4-20250514 python -m mcp_document_reader.client
```

