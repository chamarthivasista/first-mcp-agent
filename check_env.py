"""
Quick script to check if environment variables are set
"""
import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Check for GOOGLE_API_KEY
google_key = os.getenv("GOOGLE_API_KEY")
gemini_key = os.getenv("GEMINI_API_KEY")

print("=" * 60)
print("Environment Variable Check")
print("=" * 60)

if google_key:
    # Show only first and last 4 characters for security
    masked_key = f"{google_key[:8]}...{google_key[-4:]}" if len(google_key) > 12 else "***"
    print(f"[OK] GOOGLE_API_KEY is set: {masked_key}")
else:
    print("[NOT SET] GOOGLE_API_KEY is NOT set")

if gemini_key:
    masked_key = f"{gemini_key[:8]}...{gemini_key[-4:]}" if len(gemini_key) > 12 else "***"
    print(f"[OK] GEMINI_API_KEY is set: {masked_key}")
else:
    print("[NOT SET] GEMINI_API_KEY is NOT set")

print("=" * 60)

# Show .env file location
from pathlib import Path
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    print(f"[OK] .env file found at: {env_path}")
else:
    print(f"[NOT FOUND] .env file NOT found at: {env_path}")

print("=" * 60)
print("\nAll environment variables:")
for key in ["GOOGLE_API_KEY", "GEMINI_API_KEY", "API_BASE_URL"]:
    value = os.getenv(key)
    if value:
        print(f"  {key} = {value[:10]}...")
    else:
        print(f"  {key} = (not set)")
