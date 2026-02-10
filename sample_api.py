"""
Sample API using FastAPI
This script demonstrates a simple REST API with various endpoints
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

# Initialize FastAPI app
app = FastAPI(
    title="Sample API",
    description="A simple API with sample endpoints",
    version="1.0.0"
)

# Data models
class Item(BaseModel):
    id: Optional[int] = None
    name: str
    description: Optional[str] = None
    price: float
    in_stock: bool = True

class User(BaseModel):
    id: Optional[int] = None
    username: str
    email: str
    full_name: Optional[str] = None

# In-memory data storage with sample data
items_db = [
    {
        "id": 1,
        "name": "Laptop",
        "description": "High-performance laptop for professionals",
        "price": 1299.99,
        "in_stock": True
    },
    {
        "id": 2,
        "name": "Wireless Mouse",
        "description": "Ergonomic wireless mouse with precision tracking",
        "price": 29.99,
        "in_stock": True
    },
    {
        "id": 3,
        "name": "Mechanical Keyboard",
        "description": "RGB mechanical keyboard with blue switches",
        "price": 89.99,
        "in_stock": False
    },
    {
        "id": 4,
        "name": "USB-C Hub",
        "description": "Multi-port USB-C hub with HDMI and SD card reader",
        "price": 49.99,
        "in_stock": True
    },
    {
        "id": 5,
        "name": "Monitor",
        "description": "27-inch 4K monitor with IPS panel",
        "price": 399.99,
        "in_stock": True
    }
]

users_db = [
    {
        "id": 1,
        "username": "johndoe",
        "email": "john.doe@example.com",
        "full_name": "John Doe"
    },
    {
        "id": 2,
        "username": "janedoe",
        "email": "jane.doe@example.com",
        "full_name": "Jane Doe"
    },
    {
        "id": 3,
        "username": "bobsmith",
        "email": "bob.smith@example.com",
        "full_name": "Bob Smith"
    },
    {
        "id": 4,
        "username": "alicejohnson",
        "email": "alice.j@example.com",
        "full_name": "Alice Johnson"
    }
]

# Set counters to continue from the last ID
item_counter = 6
user_counter = 5


# Root endpoint
@app.get("/")
async def root():
    """Welcome endpoint"""
    return {
        "message": "Welcome to Sample API",
        "timestamp": datetime.now().isoformat(),
        "endpoints": {
            "items": "/items",
            "users": "/users",
            "docs": "/docs"
        }
    }


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }


# ITEMS ENDPOINTS
@app.get("/items", response_model=List[Item])
async def get_items():
    """Get all items"""
    return items_db


@app.get("/items/{item_id}", response_model=Item)
async def get_item(item_id: int):
    """Get a specific item by ID"""
    for item in items_db:
        if item.get("id") == item_id:
            return item
    raise HTTPException(status_code=404, detail="Item not found")


@app.post("/items", response_model=Item)
async def create_item(item: Item):
    """Create a new item"""
    global item_counter
    item_dict = item.dict()
    item_dict["id"] = item_counter
    item_counter += 1
    items_db.append(item_dict)
    return item_dict


@app.put("/items/{item_id}", response_model=Item)
async def update_item(item_id: int, item: Item):
    """Update an existing item"""
    for idx, existing_item in enumerate(items_db):
        if existing_item.get("id") == item_id:
            item_dict = item.dict()
            item_dict["id"] = item_id
            items_db[idx] = item_dict
            return item_dict
    raise HTTPException(status_code=404, detail="Item not found")


@app.delete("/items/{item_id}")
async def delete_item(item_id: int):
    """Delete an item"""
    for idx, item in enumerate(items_db):
        if item.get("id") == item_id:
            items_db.pop(idx)
            return {"message": "Item deleted successfully"}
    raise HTTPException(status_code=404, detail="Item not found")


# USERS ENDPOINTS
@app.get("/users", response_model=List[User])
async def get_users():
    """Get all users"""
    return users_db


@app.get("/users/{user_id}", response_model=User)
async def get_user(user_id: int):
    """Get a specific user by ID"""
    for user in users_db:
        if user.get("id") == user_id:
            return user
    raise HTTPException(status_code=404, detail="User not found")


@app.post("/users", response_model=User)
async def create_user(user: User):
    """Create a new user"""
    global user_counter
    user_dict = user.dict()
    user_dict["id"] = user_counter
    user_counter += 1
    users_db.append(user_dict)
    return user_dict


# SEARCH ENDPOINT
@app.get("/search")
async def search(q: str, category: Optional[str] = None):
    """Search endpoint with query parameters"""
    return {
        "query": q,
        "category": category,
        "results": [],
        "message": f"Searching for '{q}' in category '{category}'"
    }


if __name__ == "__main__":
    import uvicorn
    print("Starting Sample API server...")
    print("API Documentation available at: http://localhost:8000/docs")
    print("Alternative docs at: http://localhost:8000/redoc")
    uvicorn.run(app, host="0.0.0.0", port=8000)
