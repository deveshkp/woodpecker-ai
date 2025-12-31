#!/usr/bin/env python3
"""
Detailed Gemini API error diagnostics
"""

import os
import vertexai
from vertexai.generative_models import GenerativeModel
from dotenv import load_dotenv
import traceback

load_dotenv()

PROJECT_ID = os.getenv('GCP_PROJECT_ID')

print("=" * 60)
print("🔍 DETAILED GEMINI DIAGNOSTICS")
print("=" * 60)
print(f"Project: {PROJECT_ID}")
print()

# Test configuration
location = 'us-central1'
model_name = 'gemini-1.5-flash'

print(f"Testing: {model_name} @ {location}\n")

try:
    print("1️⃣ Initializing Vertex AI...")
    vertexai.init(project=PROJECT_ID, location=location)
    print("   ✅ Vertex AI initialized\n")
    
    print("2️⃣ Creating GenerativeModel...")
    model = GenerativeModel(model_name)
    print("   ✅ Model object created\n")
    
    print("3️⃣ Sending simple text prompt...")
    response = model.generate_content("Say hello")
    print(f"   ✅ Response received: {response.text}\n")
    
    print("🎉 SUCCESS! Gemini is working!")
    print(f"\n✅ Use these settings:")
    print(f"   VERTEX_AI_LOCATION={location}")
    print(f"   GEMINI_MODEL={model_name}")
    
except Exception as e:
    print(f"   ❌ ERROR OCCURRED\n")
    print("=" * 60)
    print("📋 FULL ERROR DETAILS:")
    print("=" * 60)
    print(f"Error Type: {type(e).__name__}")
    print(f"Error Message: {str(e)}\n")
    
    print("Stack Trace:")
    print(traceback.format_exc())
    
    print("\n" + "=" * 60)
    print("💡 POSSIBLE CAUSES:")
    print("=" * 60)
    
    error_str = str(e).lower()
    
    if '404' in error_str or 'not found' in error_str:
        print("❌ Model not found in this region")
        print("   → Try 'gemini-pro' or different region")
        print("   → Check: https://cloud.google.com/vertex-ai/docs/generative-ai/model-reference/gemini")
    
    elif '403' in error_str or 'permission' in error_str:
        print("❌ Permission denied")
        print("   → Check service account has 'Vertex AI User' role")
        print("   → Verify: gcloud projects get-iam-policy woodpecker-ai-480518")
    
    elif 'quota' in error_str:
        print("❌ Quota exceeded")
        print("   → Check quotas in GCP console")
    
    elif 'billing' in error_str:
        print("❌ Billing not enabled")
        print("   → Enable billing on project")
    
    elif 'api' in error_str:
        print("❌ API issue")
        print("   → Vertex AI API might need time to propagate (wait 1-2 minutes)")
        print("   → Or try: gcloud services enable aiplatform.googleapis.com")
    
    else:
        print("❓ Unknown error - see details above")
