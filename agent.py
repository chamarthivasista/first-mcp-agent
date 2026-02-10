"""
Google ADK Agent for Sample API with MCP Integration
Full version with MCP tools + general chat capability
"""

import os
import sys
import asyncio
import subprocess
from pathlib import Path
from google import genai
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Load environment variables
load_dotenv()

# Configuration
API_KEY = os.getenv("GOOGLE_API_KEY", "")
MODEL_ID = "gemini-2.5-flash"  # Updated to available model

# System instruction for the agent
SYSTEM_INSTRUCTION = """You are a helpful AI assistant that can manage items and users in an inventory system through API calls.

You have access to tools that let you:
- List, create, update, and delete items
- List, create, and get user information
- Search the inventory
- Check API health

When users ask about items or users, use the appropriate tools. For general questions, answer directly."""


class MCPAgent:
    def __init__(self, api_key):
        self.api_key = api_key
        self.client = genai.Client(api_key=api_key)
        self.mcp_session = None
        self.available_tools = []
        self.stdio_context = None
        self.read_stream = None
        self.write_stream = None
    
    async def connect_to_mcp(self):
        """Connect to the MCP server and discover tools"""
        try:
            # Get path to mcp_server.py
            script_dir = Path(__file__).parent
            mcp_server_path = script_dir / "mcp_server.py"
            
            if not mcp_server_path.exists():
                print(f"Warning: MCP server not found at {mcp_server_path}")
                return False
            
            # Start MCP server as subprocess
            server_params = StdioServerParameters(
                command=sys.executable,
                args=[str(mcp_server_path)],
                env=None
            )
            
            print("Starting MCP Server...")
            self.stdio_context = stdio_client(server_params)
            self.read_stream, self.write_stream = await self.stdio_context.__aenter__()
            
            # Create MCP session
            self.mcp_session = ClientSession(self.read_stream, self.write_stream)
            await self.mcp_session.__aenter__()
            await self.mcp_session.initialize()
            
            # Discover available tools
            tools_result = await self.mcp_session.list_tools()
            self.available_tools = tools_result.tools
            
            print(f"Connected to MCP Server! {len(self.available_tools)} tools available.")
            print("Tools:")
            for tool in self.available_tools:
                print(f"  - {tool.name}")
            print()
            return True
            
        except Exception as e:
            print(f"Warning: Could not connect to MCP server: {e}")
            print("Continuing in chat-only mode...\n")
            return False
    
    async def call_mcp_tool(self, tool_name: str, arguments: dict):
        """Call an MCP tool and return the result"""
        if not self.mcp_session:
            return "Error: MCP server not connected"
        
        try:
            result = await self.mcp_session.call_tool(tool_name, arguments)
            if result.content:
                return result.content[0].text if result.content else ""
            return ""
        except Exception as e:
            return f"Error calling tool {tool_name}: {str(e)}"
    
    def get_tool_definitions(self):
        """Convert MCP tools to Google GenAI function declarations"""
        if not self.available_tools:
            return []
        
        tool_defs = []
        for tool in self.available_tools:
            # Convert MCP tool schema to Google GenAI format
            params = {}
            required = []
            
            if hasattr(tool, 'inputSchema') and tool.inputSchema:
                schema = tool.inputSchema
                if 'properties' in schema:
                    params = schema['properties']
                if 'required' in schema:
                    required = schema['required']
            
            tool_def = {
                "name": tool.name,
                "description": tool.description or f"Tool: {tool.name}",
                "parameters": {
                    "type": "object",
                    "properties": params,
                    "required": required
                }
            }
            tool_defs.append(tool_def)
        
        return tool_defs
    
    async def chat(self):
        """Run the interactive chat loop"""
        print("=" * 60)
        print("Google ADK Agent - Sample API Assistant")
        print("=" * 60)
        print("\nType 'quit' or 'exit' to end the conversation")
        print("Ask me to manage items, users, or search the inventory!")
        print("I can also answer general questions.\n")
        
        # Conversation history
        conversation_history = []
        
        # Chat loop
        while True:
            try:
                # Get user input
                user_input = input("You: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ['quit', 'exit', 'bye']:
                    print("\nAgent: Goodbye! Have a great day!")
                    break
                
                # Add user message to history
                conversation_history.append({
                    "role": "user",
                    "parts": [{"text": user_input}]
                })
                
                # Generate response
                print("Agent: ", end="", flush=True)
                
                try:
                    # Prepare config with tools if MCP is connected
                    config = {
                        "system_instruction": SYSTEM_INSTRUCTION,
                        "temperature": 0.7
                    }
                    
                    if self.available_tools:
                        tool_defs = self.get_tool_definitions()
                        if tool_defs:
                            config["tools"] = [{"function_declarations": tool_defs}]
                            # Debug: Show that tools are registered (only first time)
                            if len(conversation_history) == 1:
                                print(f"[DEBUG: {len(tool_defs)} tools registered with AI]\n", flush=True)
                    
                    response = self.client.models.generate_content(
                        model=MODEL_ID,
                        contents=conversation_history,
                        config=config
                    )
                    
                    # Check if the model wants to call a function
                    if hasattr(response, 'candidates') and len(response.candidates) > 0:
                        candidate = response.candidates[0]
                        
                        # Check for function calls
                        if hasattr(candidate.content, 'parts'):
                            for part in candidate.content.parts:
                                if hasattr(part, 'function_call') and part.function_call:
                                    # Execute the MCP tool
                                    func_call = part.function_call
                                    tool_name = func_call.name
                                    tool_args = dict(func_call.args) if func_call.args else {}
                                    
                                    print(f"[Using tool: {tool_name}] ", end="", flush=True)
                                    
                                    # Call MCP tool
                                    tool_result = await self.call_mcp_tool(tool_name, tool_args)
                                    
                                    # Add function call to history
                                    conversation_history.append({
                                        "role": "model",
                                        "parts": [{"function_call": {
                                            "name": tool_name,
                                            "args": tool_args
                                        }}]
                                    })
                                    
                                    # Add function response to history
                                    conversation_history.append({
                                        "role": "user",
                                        "parts": [{"function_response": {
                                            "name": tool_name,
                                            "response": {"result": tool_result}
                                        }}]
                                    })
                                    
                                    # Get final response with tool result
                                    final_response = self.client.models.generate_content(
                                        model=MODEL_ID,
                                        contents=conversation_history,
                                        config=config
                                    )
                                    
                                    print(final_response.text)
                                    
                                    # Add final response to history
                                    conversation_history.append({
                                        "role": "model",
                                        "parts": [{"text": final_response.text}]
                                    })
                                    break
                                elif hasattr(part, 'text') and part.text:
                                    # Regular text response
                                    print(part.text)
                                    conversation_history.append({
                                        "role": "model",
                                        "parts": [{"text": part.text}]
                                    })
                        else:
                            # Fallback to text response
                            response_text = response.text
                            print(response_text)
                            conversation_history.append({
                                "role": "model",
                                "parts": [{"text": response_text}]
                            })
                    else:
                        # Fallback
                        response_text = response.text if hasattr(response, 'text') else str(response)
                        print(response_text)
                        conversation_history.append({
                            "role": "model",
                            "parts": [{"text": response_text}]
                        })
                    
                except Exception as e:
                    print(f"Error: {e}")
                    # Remove the failed user message from history
                    conversation_history.pop()
                
                print()  # New line
                
            except KeyboardInterrupt:
                print("\n\nAgent: Goodbye! Have a great day!")
                break
            except Exception as e:
                print(f"\nError: {e}")
                print("Please try again or type 'quit' to exit.\n")
    
    async def cleanup(self):
        """Clean up MCP connection"""
        if self.mcp_session:
            try:
                await self.mcp_session.__aexit__(None, None, None)
            except:
                pass
        
        if self.stdio_context:
            try:
                await self.stdio_context.__aexit__(None, None, None)
            except:
                pass


async def main():
    """Main entry point"""
    # Check if API key is set
    if not API_KEY:
        print("\nERROR: GOOGLE_API_KEY environment variable is not set!")
        print("\nPlease set your Google API key:")
        print("1. Open the .env file in this directory")
        print("2. Add the line: GOOGLE_API_KEY=your_api_key_here")
        print("3. Run the agent again\n")
        sys.exit(1)
    
    # Create agent
    agent = MCPAgent(API_KEY)
    
    # Try to connect to MCP server
    await agent.connect_to_mcp()
    
    # Start chat
    try:
        await agent.chat()
    finally:
        await agent.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
