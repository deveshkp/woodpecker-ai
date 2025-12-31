#!/usr/bin/env python3
"""
Test using google-generativeai SDK instead of vertexai
This is the newer, simpler SDK for Gemini
"""

import os
from dotenv import load_dotenv

load_dotenv()

print("=" * 60)
print("🔍 TESTING GOOGLE GENERATIVE AI SDK")
print("=" * 60)

try:
    import google.generativeai as genai
    print("✅ google-generativeai SDK installed\n")
except ImportError:
    print("❌ google-generativeai not installed")
    print("   Installing now...")
    os.system("pip install -q google-generativeai")
    import google.generativeai as genai
    print("✅ Installed!\n")

# Try with API key approach
print("Testing Gemini API...\n")

# Check if we have GOOGLE_API_KEY env var
api_key = os.getenv('GOOGLE_API_KEY')
if not api_key:
    print("❌ GOOGLE_API_KEY not set in .env")
    print("\n💡 You need a Gemini API key from:")
    print("   https://makersuite.google.com/app/apikey")
    print("\n   OR we can use Vertex AI with service account...")
    exit(1)

genai.configure(api_key=api_key)

# List available models
print("Available Gemini models:")
for model in genai.list_models():
    if 'gemini' in model.name.lower():
        print(f"   • {model.name}")

print("\n🧪 Testing gemini-1.5-flash...")
model = genai.GenerativeModel('gemini-1.5-flash')
response = model.generate_content("Say 'Hello GridPulse!' in JSON format")

print(f"✅ Response: {response.text}")
print("\n🎉 Gemini API is working!")
