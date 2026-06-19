# PDF 研究助手

基于 **DeepSeek API** + **MCP（模型上下文协议）** 的单一用途 AI 代理，用于查询、摘要和分析本地 PDF 文档。

## 架构

```
用户提问
   ↓
main.py（编排循环）
   ↓
DeepSeek API（选择工具 + 生成回答）
   ↓
MCP Client ──stdio──► pdf_mcp_server.py
                           ├── list_pdfs
                           ├── extract_pdf_text
                           ├── search_in_pdfs
                           └── get_pdf_metadata
```

## 环境要求

- Python 3.11+
- DeepSeek API Key（[platform.deepseek.com](https://platform.deepseek.com/) 注册并创建）

## 快速开始

### 1. 安装依赖

```bash
cd exp2
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

### 2. 配置 API Key

```bash
copy .env.example .env
```

编辑 `.env`，填入你的 Key：

```env
DEEPSEEK_API_KEY=sk-xxxxxxxx
```

### 3. 放入 PDF 文件

将 PDF 复制到 `pdfs/` 目录。

### 4. 运行

单次提问：

```bash
python main.py "列出所有 PDF，并摘要 report.pdf 的前 3 页"
```

交互模式：

```bash
python main.py -i
```

工具调用日志会输出到 stderr，最终回答输出到 stdout。

## MCP 工具说明

| 工具 | 功能 |
|------|------|
| `list_pdfs` | 列出 `pdfs/` 目录下所有 PDF |
| `extract_pdf_text` | 按页范围提取正文 |
| `search_in_pdfs` | 关键词搜索，返回页码与片段 |
| `get_pdf_metadata` | 页数、大小、文档元数据 |

## 作业对应关系

| 要求 | 实现 |
|------|------|
| 工具使用 / 技能 | 4 种 PDF 相关 MCP 工具 |
| 上下文集成（MCP） | `pdf_mcp_server.py` + `orchestrator.py` 中的 MCP Client |
| Vibe Coding | 基础代码由 AI 生成；**system prompt** 见 `prompts.py`，**编排循环** 见 `orchestrator.py` |

## 单独测试 MCP Server

```bash
set PDF_DIRECTORY=./pdfs
python pdf_mcp_server.py
```

（供 Cursor / MCP Inspector 等客户端连接调试。）

## 示例问题

- 「有哪些 PDF？」
- 「在 lecture.pdf 里搜索 machine learning」
- 「总结 notes.pdf 第 1–5 页的主要内容」
- 「report.pdf 有多少页？」

## 注意事项

- 请勿将 `.env` 提交到 Git。
- 长文档会自动截断工具返回内容，避免超出 token 限制。
- 若 API 报错，检查 Key 是否有效、账户是否有余额。
