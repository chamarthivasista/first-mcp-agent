"""
MCP Server for FastAPI Sample API
This server exposes the FastAPI application's functionality through MCP tools
"""

import asyncio
import requests
from mcp.server import Server
from mcp.types import Tool, TextContent
import json

# Configuration
API_BASE_URL = "http://localhost:8000"

# Initialize MCP server
app = Server("sample-api-mcp-server")


# Helper function to make API requests
def api_request(method: str, endpoint: str, data=None):
    """Make an HTTP request to the FastAPI application"""
    url = f"{API_BASE_URL}{endpoint}"
    try:
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        elif method == "PUT":
            response = requests.put(url, json=data)
        elif method == "DELETE":
            response = requests.delete(url)
        else:
            return {"error": f"Unsupported HTTP method: {method}"}
        
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"API request failed: {str(e)}"}


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List all available MCP tools"""
    return [
        Tool(
            name="list_items",
            description="Get all items from the inventory",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
        Tool(
            name="get_item",
            description="Get a specific item by its ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "item_id": {
                        "type": "integer",
                        "description": "The ID of the item to retrieve"
                    }
                },
                "required": ["item_id"]
            }
        ),
        Tool(
            name="create_item",
            description="Create a new item in the inventory",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "The name of the item"
                    },
                    "description": {
                        "type": "string",
                        "description": "Description of the item"
                    },
                    "price": {
                        "type": "number",
                        "description": "Price of the item"
                    },
                    "in_stock": {
                        "type": "boolean",
                        "description": "Whether the item is in stock",
                        "default": True
                    }
                },
                "required": ["name", "price"]
            }
        ),
        Tool(
            name="update_item",
            description="Update an existing item",
            inputSchema={
                "type": "object",
                "properties": {
                    "item_id": {
                        "type": "integer",
                        "description": "The ID of the item to update"
                    },
                    "name": {
                        "type": "string",
                        "description": "The name of the item"
                    },
                    "description": {
                        "type": "string",
                        "description": "Description of the item"
                    },
                    "price": {
                        "type": "number",
                        "description": "Price of the item"
                    },
                    "in_stock": {
                        "type": "boolean",
                        "description": "Whether the item is in stock"
                    }
                },
                "required": ["item_id", "name", "price"]
            }
        ),
        Tool(
            name="delete_item",
            description="Delete an item from the inventory",
            inputSchema={
                "type": "object",
                "properties": {
                    "item_id": {
                        "type": "integer",
                        "description": "The ID of the item to delete"
                    }
                },
                "required": ["item_id"]
            }
        ),
        Tool(
            name="list_users",
            description="Get all users",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
        Tool(
            name="get_user",
            description="Get a specific user by their ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "integer",
                        "description": "The ID of the user to retrieve"
                    }
                },
                "required": ["user_id"]
            }
        ),
        Tool(
            name="create_user",
            description="Create a new user",
            inputSchema={
                "type": "object",
                "properties": {
                    "username": {
                        "type": "string",
                        "description": "Username for the new user"
                    },
                    "email": {
                        "type": "string",
                        "description": "Email address of the user"
                    },
                    "full_name": {
                        "type": "string",
                        "description": "Full name of the user"
                    }
                },
                "required": ["username", "email"]
            }
        ),
        Tool(
            name="search",
            description="Search for items using a query",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query"
                    },
                    "category": {
                        "type": "string",
                        "description": "Optional category to filter by"
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="health_check",
            description="Check if the API is running and healthy",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls from the MCP client"""
    
    try:
        if name == "list_items":
            result = api_request("GET", "/items")
        
        elif name == "get_item":
            item_id = arguments["item_id"]
            result = api_request("GET", f"/items/{item_id}")
        
        elif name == "create_item":
            data = {
                "name": arguments["name"],
                "price": arguments["price"],
                "description": arguments.get("description"),
                "in_stock": arguments.get("in_stock", True)
            }
            result = api_request("POST", "/items", data)
        
        elif name == "update_item":
            item_id = arguments["item_id"]
            data = {
                "name": arguments["name"],
                "price": arguments["price"],
                "description": arguments.get("description"),
                "in_stock": arguments.get("in_stock", True)
            }
            result = api_request("PUT", f"/items/{item_id}", data)
        
        elif name == "delete_item":
            item_id = arguments["item_id"]
            result = api_request("DELETE", f"/items/{item_id}")
        
        elif name == "list_users":
            result = api_request("GET", "/users")
        
        elif name == "get_user":
            user_id = arguments["user_id"]
            result = api_request("GET", f"/users/{user_id}")
        
        elif name == "create_user":
            data = {
                "username": arguments["username"],
                "email": arguments["email"],
                "full_name": arguments.get("full_name")
            }
            result = api_request("POST", "/users", data)
        
        elif name == "search":
            query = arguments["query"]
            category = arguments.get("category")
            endpoint = f"/search?q={query}"
            if category:
                endpoint += f"&category={category}"
            result = api_request("GET", endpoint)
        
        elif name == "health_check":
            result = api_request("GET", "/health")
        
        else:
            result = {"error": f"Unknown tool: {name}"}
        
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    
    except Exception as e:
        return [TextContent(
            type="text",
            text=json.dumps({"error": str(e)}, indent=2)
        )]


async def main():
    """Run the MCP server"""
    from mcp.server.stdio import stdio_server
    
    async with stdio_server() as (read_stream, write_stream):
        print("MCP Server starting...", flush=True)
        print(f"Connected to API at: {API_BASE_URL}", flush=True)
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
