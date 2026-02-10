"""
List available Google AI models
"""
from google import genai
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY", "")

if not API_KEY:
    print("ERROR: GOOGLE_API_KEY not set")
    exit(1)

client = genai.Client(api_key=API_KEY)

print("Available models:")
print("=" * 60)

try:
    models = client.models.list()
    for model in models:
        print(f"- {model.name}")
        if hasattr(model, 'supported_generation_methods'):
            print(f"  Methods: {model.supported_generation_methods}")
except Exception as e:
    print(f"Error: {e}")
