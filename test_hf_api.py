"""Test script to verify Hugging Face API key functionality"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv('HUGGINGFACE_API_KEY')

print("=" * 50)
print("Testing Hugging Face API Key")
print("=" * 50)

if not API_KEY:
    print("❌ ERROR: HUGGINGFACE_API_KEY not found in environment!")
    exit(1)

print(f"[OK] API Key found: {API_KEY[:15]}...")

# Test with a simple text generation request
print("\nTesting API connectivity...")
url = "https://api-inference.huggingface.co/models/gpt2"
headers = {"Authorization": f"Bearer {API_KEY}"}
payload = {"inputs": "Hello, world!"}

try:
    response = requests.post(url, headers=headers, json=payload, timeout=30)
    print(f"Response status code: {response.status_code}")
    
    if response.status_code == 200:
        print("[OK] API connection successful!")
        print(f"Response: {response.json()}")
    elif response.status_code == 401:
        print("[ERROR] Invalid API key (401 Unauthorized)")
        print(f"Response: {response.text}")
    elif response.status_code == 503:
        print("[WARN] API model is loading (503). This is normal for first requests.")
        print(f"Response: {response.json()}")
    else:
        print(f"[WARN] Unexpected response: {response.status_code}")
        print(f"Response: {response.text}")
        
except Exception as e:
    print(f"❌ ERROR: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 50)
