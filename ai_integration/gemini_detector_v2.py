"""
Gemini AI Helper - Using Google AI Studio API (simpler approach)
"""

import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()


class GeminiHotspotDetector:
    """Call Gemini 1.5 Flash for thermal image hotspot detection using AI Studio API"""
    
    def __init__(self):
        """Initialize Gemini model with API key"""
        
        # Load API key
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in .env file")
        
        # Configure Gemini
        genai.configure(api_key=api_key)
        
        # Initialize model
        self.model_name = 'gemini-2.5-flash'
        self.model = genai.GenerativeModel(self.model_name)
        
        print(f"✅ Initialized Gemini model: {self.model_name}")
        print(f"   Using Google AI Studio API")
    
    def create_prompt(self, event_data):
        """
        Create prompt for hotspot detection
        
        Args:
            event_data (dict): Event with temp_delta, image_url, etc.
        
        Returns:
            str: Formatted prompt
        """
        
        prompt = f"""You are an expert thermal imaging analyst for power line inspection.

CRITICAL: Analyze the VISUAL CONTENT of this thermal image. Do NOT rely solely on temperature numbers - they may be sensor readings that need visual confirmation.

Context Data (for reference only):
- Temperature Delta: {event_data['temp_delta']:.1f}°C (difference between max and ambient)
- Ambient Temperature: {event_data['ambient_temp']:.1f}°C
- Max Temperature: {event_data['max_temp']:.1f}°C
- Location: ({event_data['lat']}, {event_data['lon']})

Your Task - LOOK AT THE IMAGE:
1. Examine the thermal image carefully for VISUAL indicators:
   - HOTSPOT: Bright white/yellow spots, concentrated heat areas, glowing points
   - NORMAL: Uniform coloring, no bright spots, consistent temperature distribution
   
2. A TRUE HOTSPOT shows:
   - Distinct bright spots (white/yellow/orange in thermal view)
   - Concentrated heat at a specific point (connection, joint, component)
   - Clear visual anomaly compared to surroundings
   - Sharp temperature gradient visible in the image

3. NORMAL equipment shows:
   - Even color distribution
   - No bright concentrated spots
   - Uniform thermal signature
   - Gradual temperature changes only

4. IGNORE the temperature delta if the image looks visually normal!
   - Temperature sensors can be misleading
   - Trust what you SEE in the image first
   - Only flag as hotspot if you see clear visual evidence

Respond in JSON format ONLY:
{{
  "defect_type": "hotspot" | "normal",
  "risk_score": 0-100,
  "explanation": "What you SEE in the image (describe visual features)",
  "action": "Recommended action"
}}

Example responses:
- True hotspot: {{"defect_type": "hotspot", "risk_score": 95, "explanation": "Bright white spot visible at connection point, clear concentrated heat signature", "action": "URGENT - Dispatch crew immediately"}}
- False alarm: {{"defect_type": "normal", "risk_score": 15, "explanation": "Uniform thermal coloring, no bright spots visible, temperature reading may be sensor error", "action": "Continue monitoring"}}

REMEMBER: If you don't see a clear bright spot or concentrated heat area in the IMAGE, it's NORMAL regardless of temperature numbers!
"""
        
        return prompt
    
    def detect_hotspot(self, event_data):
        """
        Call Gemini to detect hotspot in thermal image
        
        Args:
            event_data (dict): Event with image_url, temp_delta, etc.
        
        Returns:
            dict: Detection results (defect_type, risk_score, explanation, action)
        """
        
        try:
            # Create prompt
            prompt = self.create_prompt(event_data)
            
            # Get image URL and extract image name
            image_url = event_data['image_url']
            image_name = image_url.split('/')[-1].split('?')[0]  # Extract filename, remove query params
            
            print(f"\n{'='*70}")
            print(f"🤖 GEMINI AI ANALYSIS")
            print(f"{'='*70}")
            print(f"📸 Image: {image_name}")
            print(f"🌡️  Temperature Data:")
            print(f"   • Ambient: {event_data['ambient_temp']:.1f}°C")
            print(f"   • Max: {event_data['max_temp']:.1f}°C")
            print(f"   • Delta: {event_data['temp_delta']:.1f}°C")
            print(f"📍 Location: ({event_data['lat']:.4f}, {event_data['lon']:.4f})")
            print(f"🆔 Event ID: {event_data['event_id'][:8]}...")
            
            # Always generate fresh signed URL (old ones may have expired)
            print(f"📥 Downloading image from GCS...")
            from simulator.gcs_helper import GCSHelper
            gcs_helper = GCSHelper()
            image_url = gcs_helper.generate_signed_url(image_name)
            
            # Download image for AI Studio API
            import requests
            image_response = requests.get(image_url)
            if image_response.status_code != 200:
                raise Exception(f"Failed to download image: HTTP {image_response.status_code}")
            
            print(f"✅ Image downloaded ({len(image_response.content)} bytes)")
            
            # Upload image to Gemini
            import tempfile
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
                tmp.write(image_response.content)
                tmp_path = tmp.name
            
            print(f"📤 Uploading to Gemini File API...")
            # Upload to Gemini File API
            uploaded_file = genai.upload_file(tmp_path)
            print(f"✅ Uploaded to Gemini")
            
            # Generate content with image
            print(f"🧠 Analyzing with {self.model_name}...")
            response = self.model.generate_content([prompt, uploaded_file])
            
            # Clean up temp file
            os.unlink(tmp_path)
            
            # Parse JSON response
            response_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith('```'):
                response_text = response_text.split('```')[1]
                if response_text.startswith('json'):
                    response_text = response_text[4:]
                response_text = response_text.strip()
            
            result = json.loads(response_text)
            
            # Add metadata
            result['event_id'] = event_data['event_id']
            result['drone_id'] = event_data['drone_id']
            result['ts'] = event_data['ts']
            result['lat'] = event_data['lat']
            result['lon'] = event_data['lon']
            result['temp_delta'] = event_data['temp_delta']
            result['image_name'] = image_name  # Add for tracking
            
            # Add is_hotspot flag for easier filtering
            result['is_hotspot'] = result['defect_type'] == 'hotspot'
            
            print(f"\n{'─'*70}")
            print(f"🎯 GEMINI DECISION:")
            print(f"{'─'*70}")
            
            # Color-coded output
            if result['is_hotspot']:
                print(f"🔴 HOTSPOT DETECTED!")
                print(f"   Risk Score: {result['risk_score']}/100")
                print(f"   Type: {result['defect_type']}")
            else:
                print(f"🟢 NORMAL - No hotspot")
                print(f"   Risk Score: {result['risk_score']}/100")
                print(f"   Type: {result['defect_type']}")
            
            print(f"\n💡 Explanation:")
            print(f"   {result['explanation']}")
            print(f"\n📋 Action:")
            print(f"   {result['action']}")
            print(f"{'='*70}\n")
            
            return result
            
        except Exception as e:
            print(f"\n{'='*70}")
            print(f"❌ ERROR CALLING GEMINI")
            print(f"{'='*70}")
            print(f"Image: {image_name if 'image_name' in locals() else 'unknown'}")
            print(f"Error: {str(e)}")
            print(f"{'='*70}\n")
            
            # Return safe default
            return {
                'event_id': event_data['event_id'],
                'drone_id': event_data['drone_id'],
                'ts': event_data['ts'],
                'lat': event_data['lat'],
                'lon': event_data['lon'],
                'defect_type': 'none',
                'risk_score': 0,
                'explanation': f'Error: {str(e)}',
                'action': 'Manual review required',
                'is_hotspot': False,
                'image_name': image_name if 'image_name' in locals() else 'unknown'
            }
