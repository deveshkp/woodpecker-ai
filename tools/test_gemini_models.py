#!/usr/bin/env python3
"""
Test different Gemini model configurations to find what works
"""

import os
import vertexai
from vertexai.generative_models import GenerativeModel, Part
from dotenv import load_dotenv

load_dotenv()

# Configuration
PROJECT_ID = os.getenv('GCP_PROJECT_ID')
TEST_IMAGE_URL = 'https://storage.googleapis.com/wp-ai-bucket/photos/thermal_images/wpi_12.png'

# Model variations to try
MODEL_CONFIGS = [
    # Flash models
    {'location': 'us-central1', 'model': 'gemini-1.5-flash'},
    {'location': 'us-central1', 'model': 'gemini-1.5-flash-001'},
    {'location': 'us-central1', 'model': 'gemini-1.5-flash-002'},
    {'location': 'us-east4', 'model': 'gemini-1.5-flash'},
    {'location': 'us-west1', 'model': 'gemini-1.5-flash'},
    
    # Pro models
    {'location': 'us-central1', 'model': 'gemini-1.5-pro'},
    {'location': 'us-central1', 'model': 'gemini-1.5-pro-001'},
    {'location': 'us-central1', 'model': 'gemini-1.5-pro-002'},
    
    # Legacy
    {'location': 'us-central1', 'model': 'gemini-pro'},
    {'location': 'us-central1', 'model': 'gemini-pro-vision'},
]

def test_model(location, model_name):
    """Test a specific model configuration"""
    try:
        print(f"\n🧪 Testing: {model_name} @ {location}")
        
        # Initialize
        vertexai.init(project=PROJECT_ID, location=location)
        model = GenerativeModel(model_name)
        
        # Simple text prompt first
        print("   📝 Testing text generation...")
        response = model.generate_content("Say 'Hello' in JSON format: {\"message\": \"...\"}")
        print(f"   ✅ Text works: {response.text[:50]}")
        
        # Now test with image
        print("   🖼️  Testing multimodal (text + image)...")
        image_part = Part.from_uri(TEST_IMAGE_URL, mime_type="image/png")
        response = model.generate_content([
            "Describe this image in one sentence.",
            image_part
        ])
        print(f"   ✅ Multimodal works: {response.text[:80]}")
        
        print(f"   🎉 SUCCESS: {model_name} @ {location}")
        return True
        
    except Exception as e:
        error_msg = str(e)
        if '404' in error_msg:
            print(f"   ❌ Not found")
        elif '403' in error_msg:
            print(f"   ❌ Permission denied")
        elif 'API' in error_msg:
            print(f"   ❌ API not enabled")
        else:
            print(f"   ❌ Error: {error_msg[:100]}")
        return False

def main():
    print("=" * 60)
    print("🔍 GEMINI MODEL CONFIGURATION TEST")
    print("=" * 60)
    print(f"Project: {PROJECT_ID}")
    print(f"Test Image: {TEST_IMAGE_URL}")
    print(f"Testing {len(MODEL_CONFIGS)} configurations...")
    
    working_configs = []
    
    for config in MODEL_CONFIGS:
        if test_model(config['location'], config['model']):
            working_configs.append(config)
    
    print("\n" + "=" * 60)
    print("📊 RESULTS")
    print("=" * 60)
    
    if working_configs:
        print(f"✅ Found {len(working_configs)} working configuration(s):\n")
        for config in working_configs:
            print(f"   • {config['model']} @ {config['location']}")
        
        print("\n🎯 RECOMMENDED CONFIGURATION:")
        best = working_configs[0]
        print(f"""
Update your .env file:

VERTEX_AI_LOCATION={best['location']}
GEMINI_MODEL={best['model']}
        """)
    else:
        print("❌ No working configurations found!")
        print("\n🔧 Troubleshooting steps:")
        print("   1. Enable Vertex AI API:")
        print("      gcloud services enable aiplatform.googleapis.com")
        print("   2. Check billing is enabled on project")
        print("   3. Verify service account has 'Vertex AI User' role")
        print("   4. Check quota limits in GCP console")

if __name__ == "__main__":
    main()
