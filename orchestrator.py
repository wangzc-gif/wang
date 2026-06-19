"""Orchestration loop: DeepSeek LLM + MCP PDF tools."""

from __future__ import annotations

import json
import sys
from contextlib import AsyncExitStack
from pathlib import Path
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import OpenAI

from config import (
    DEEPSEEK_API_KEY,
    DEEPSEEK_BASE_URL,
    DEEPSEEK_MODEL,
    MAX_TOOL_RESULT_CHARS,
    MAX_TURNS,
    PDF_DIRECTORY,
)
from prompts import SYSTEM_PROMPT


def _truncate(text: str, limit: int = MAX_TOOL_RESULT_CHARS) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n\n... (truncated, {len(text) - limit} chars omitted)"


def _mcp_tools_to_openai(tools: list[Any]) -> list[dict[str, Any]]:
    return [
        {
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description or "",
                "parameters": tool.inputSchema,
            },
        }
        for tool in tools
    ]


def _tool_result_text(result: Any) -> str:
    parts: list[str] = []
    for block in result.content:
        if hasattr(block, "text"):
            parts.append(block.text)
        else:
            parts.append(str(block))
    return _truncate("\n".join(parts) if parts else "(empty tool result)")


async def run_agent(user_query: str) -> str:
    if not DEEPSEEK_API_KEY or DEEPSEEK_API_KEY.startswith("sk-your"):
        raise ValueError(
            "DEEPSEEK_API_KEY is not set. Copy .env.example to .env and add your key."
        )

    PDF_DIRECTORY.mkdir(parents=True, exist_ok=True)
    server_script = Path(__file__).parent / "pdf_mcp_server.py"

    client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL)
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_query},
    ]

    async with AsyncExitStack() as stack:
        server_params = StdioServerParameters(
            command=sys.executable,
            args=[str(server_script)],
            env={"PDF_DIRECTORY": str(PDF_DIRECTORY)},
        )
        read, write = await stack.enter_async_context(stdio_client(server_params))
        session = await stack.enter_async_context(ClientSession(read, write))
        await session.initialize()

        list_result = await session.list_tools()
        openai_tools = _mcp_tools_to_openai(list_result.tools)

        for turn in range(MAX_TURNS):
            response = client.chat.completions.create(
                model=DEEPSEEK_MODEL,
                messages=messages,
                tools=openai_tools,
                tool_choice="auto",
            )
            choice = response.choices[0]
            assistant_message = choice.message

            if not assistant_message.tool_calls:
                return assistant_message.content or "(No response)"

            messages.append(
                {
                    "role": "assistant",
                    "content": assistant_message.content,
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments,
                            },
                        }
                        for tc in assistant_message.tool_calls
                    ],
                }
            )

            for tool_call in assistant_message.tool_calls:
                name = tool_call.function.name
                try:
                    args = json.loads(tool_call.function.arguments or "{}")
                except json.JSONDecodeError:
                    args = {}

                print(f"  [tool] {name}({json.dumps(args, ensure_ascii=False)})", file=sys.stderr)
                result = await session.call_tool(name, args)
                content = _tool_result_text(result)

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": content,
                    }
                )

        return "Reached maximum tool-call turns without a final answer. Try a simpler question."
