# test_mcp_standalone.py
import asyncio
import sys
import os
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_mcp():
    server_script = Path(__file__).parent / "pdf_mcp_server.py"
    pdf_dir = Path(__file__).parent / "pdfs"
    
    print(f"📁 PDF 目录: {pdf_dir}")
    print(f"📄 MCP 服务器: {server_script}")
    print(f"✅ 服务器存在: {server_script.exists()}")
    print(f"📂 PDF 目录存在: {pdf_dir.exists()}")
    
    if pdf_dir.exists():
        pdf_files = list(pdf_dir.glob("*.pdf"))
        print(f"📚 PDF 文件: {[f.name for f in pdf_files]}")
    
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(server_script)],
        env={"PDF_DIRECTORY": str(pdf_dir)},
    )
    
    print("\n🔄 正在连接 MCP 服务器...")
    
    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                print("✅ 连接成功！正在初始化...")
                await session.initialize()
                print("✅ 初始化成功！")
                
                # 列出可用工具
                tools = await session.list_tools()
                print(f"\n🔧 可用工具: {[t.name for t in tools.tools]}")
                
                # 测试 list_pdfs
                print("\n📖 测试 list_pdfs...")
                result = await session.call_tool("list_pdfs", {})
                print(f"结果: {result.content[0].text if result.content else '空'}")
                
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_mcp())