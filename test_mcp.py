"""
Debug script to test MCP connection and tool calling
"""
import asyncio
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_mcp():
    """Test MCP server connection"""
    try:
        # Get path to mcp_server.py
        script_dir = Path(__file__).parent
        mcp_server_path = script_dir / "mcp_server.py"
        
        print(f"1. MCP Server path: {mcp_server_path}")
        print(f"2. File exists: {mcp_server_path.exists()}\n")
        
        # Start MCP server
        server_params = StdioServerParameters(
            command=sys.executable,
            args=[str(mcp_server_path)],
            env=None
        )
        
        print("3. Starting MCP server...")
        stdio_context = stdio_client(server_params)
        read_stream, write_stream = await stdio_context.__aenter__()
        
        # Create session
        print("4. Creating MCP session...")
        mcp_session = ClientSession(read_stream, write_stream)
        await mcp_session.__aenter__()
        await mcp_session.initialize()
        
        # List tools
        print("5. Listing tools...\n")
        tools_result = await mcp_session.list_tools()
        
        print(f"Found {len(tools_result.tools)} tools:")
        for tool in tools_result.tools:
            print(f"  - {tool.name}: {tool.description}")
        
        # Test calling list_items
        print("\n6. Testing list_items tool...")
        result = await mcp_session.call_tool("list_items", {})
        print(f"Result: {result.content[0].text[:200]}...")
        
        # Cleanup
        await mcp_session.__aexit__(None, None, None)
        await stdio_context.__aexit__(None, None, None)
        
        print("\n✓ MCP connection test successful!")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_mcp())
