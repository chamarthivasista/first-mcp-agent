# Sample Python API with Google ADK Agent

A REST API built with FastAPI, enhanced with an intelligent agent using Google ADK (Agent Development Kit) and MCP (Model Context Protocol).

## 🌟 Features

### FastAPI Backend
- **CRUD Operations** for Items and Users
- **Health Check** endpoint
- **Search** functionality with query parameters
- **Automatic API Documentation** (Swagger UI and ReDoc)
- **Data Validation** using Pydantic models

### MCP Server
- Exposes API functionality as MCP tools
- Enables AI agents to interact with the API
- 10 tools for complete API control

### Google ADK Agent
- Natural language interface to the API
- Conversational AI powered by Google Gemini
- Can manage items and users through chat

## 📦 Installation

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Configure Google API Key:**
   - Get your API key from [Google AI Studio](https://aistudio.google.com/apikey)
   - Open `.env` file and add your key:
   ```
   GOOGLE_API_KEY=your_actual_api_key_here
   ```

## 🚀 Quick Start

The system has been streamlined - you only need to start **two components**:

### 1. Start the FastAPI Backend
```bash
python sample_api.py
```
The API will be available at `http://localhost:8000`

### 2. Run the Google ADK Agent
```bash
python agent.py
```
The agent will automatically start the MCP server as a subprocess and connect to it. Start chatting with your AI assistant!

## 💬 Using the Agent

Once the agent is running, you can interact with it using natural language:

**Example conversations:**
```
You: Show me all items in the inventory
Agent: [Lists all items with details]

You: Create a new item called Headphones priced at $79.99
Agent: [Creates the item and confirms]

You: What users do we have?
Agent: [Lists all users]

You: Delete the item with ID 3
Agent: [Deletes the item and confirms]

You: Is the API healthy?
Agent: [Checks health status]
```

## 📚 API Documentation

Once the API server is running:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🛠️ Available MCP Tools

The agent has access to these tools:
1. `list_items` - Get all items
2. `get_item` - Get specific item by ID
3. `create_item` - Create new item
4. `update_item` - Update existing item
5. `delete_item` - Delete item
6. `list_users` - Get all users
7. `get_user` - Get specific user
8. `create_user` - Create new user
9. `search` - Search for items
10. `health_check` - Check API health

## 📍 Available Endpoints

### General
- `GET /` - Welcome message with endpoint list
- `GET /health` - Health check

### Items
- `GET /items` - Get all items
- `GET /items/{item_id}` - Get specific item
- `POST /items` - Create new item
- `PUT /items/{item_id}` - Update item
- `DELETE /items/{item_id}` - Delete item

### Users
- `GET /users` - Get all users
- `GET /users/{user_id}` - Get specific user
- `POST /users` - Create new user

### Search
- `GET /search?q=query&category=optional` - Search with query parameters

## 🔧 Direct API Usage (without Agent)

### Create an Item (using curl)
```bash
curl -X POST "http://localhost:8000/items" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Sample Item",
    "description": "This is a test item",
    "price": 29.99,
    "in_stock": true
  }'
```

### Get All Items
```bash
curl http://localhost:8000/items
```

### Create a User
```bash
curl -X POST "http://localhost:8000/users" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "email": "john@example.com",
    "full_name": "John Doe"
  }'
```

## 🛑 Stopping Services

### Stop FastAPI (if running in terminal)
Press `Ctrl + C` in the terminal running `sample_api.py`

### Stop Agent (if running in terminal)
Type `quit`, `exit`, or `bye` in the agent chat, or press `Ctrl + C`
The MCP server will automatically stop when the agent exits.

### Stop All Python Processes
```bash
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force
```

## 📁 Project Structure

```
agent/
├── sample_api.py      # FastAPI backend application
├── mcp_server.py      # MCP server exposing API as tools
├── agent.py           # Google ADK agent with chat interface
├── requirements.txt   # Python dependencies
├── .env              # Environment configuration (API keys)
├── .env.example      # Environment template
└── README.md         # This file
```

## 🔐 Environment Variables

Create a `.env` file with:
```
GOOGLE_API_KEY=your_google_api_key_here
```

## 🧪 Testing with Interactive Docs

The easiest way to test the API directly is through Swagger UI at http://localhost:8000/docs where you can:
1. Explore all endpoints
2. Try out requests directly in the browser
3. See request/response examples
4. View data models

## 📝 Sample Data

The API comes pre-loaded with:
- **5 Items**: Laptop, Wireless Mouse, Mechanical Keyboard, USB-C Hub, Monitor
- **4 Users**: johndoe, janedoe, bobsmith, alicejohnson
