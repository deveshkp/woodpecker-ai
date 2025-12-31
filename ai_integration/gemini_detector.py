"""
Gemini AI Helper - Call Vertex AI/Gemini for hotspot detection
"""

import os
import json
import vertexai
from vertexai.generative_models import GenerativeModel, Part
from dotenv import load_dotenv

load_dotenv()


class GeminiHotspotDetector:
    """Call Gemini 1.5 Flash for thermal image hotspot detection"""
    
    def __init__(self):
        """Initialize Vertex AI and Gemini model"""
        
        # Load configuration
        self.project_id = os.getenv('GCP_PROJECT_ID')
        self.location = os.getenv('VERTEX_AI_LOCATION', 'us-east5')
        self.model_name = os.getenv('GEMINI_MODEL', 'gemini-1.5-flash-002')
        
        # Initialize Vertex AI
        vertexai.init(project=self.project_id, location=self.location)
        
        # Initialize Gemini model
        self.model = GenerativeModel(self.model_name)
        
        print(f"✅ Initialized Gemini model: {self.model_name}")
        print(f"   Project: {self.project_id}")
        print(f"   Location: {self.location}")
    
    def create_prompt(self, event_data):
        """
        Create prompt for hotspot detection
        
        Args:
            event_data (dict): Event with temp_delta, image_url, etc.
        
        Returns:
            str: Formatted prompt
        """
        
        prompt = f"""You are an expert thermal imaging analyst for power line inspection.

Analyze this thermal image of electrical infrastructure and determine if there is a hotspot or defect.

Context Data:
- Temperature Delta: {event_data['temp_delta']:.1f}°C (difference between max and ambient)
- Ambient Temperature: {event_data['ambient_temp']:.1f}°C
- Max Temperature: {event_data['max_temp']:.1f}°C
- Location: ({event_data['lat']}, {event_data['lon']})

Detection Criteria:
- HOTSPOT: Temperature delta > 25°C indicates potential electrical fault
- NORMAL: Temperature delta < 25°C is typical operating range

Your Task:
1. Analyze the thermal image for hotspots, bright spots, or temperature anomalies
2. Determine the defect type: "hotspot", "normal", or "none" (if image unclear)
3. Assign a risk score (0-100, where 100 is critical)
4. Provide a brief explanation
5. Recommend action

Respond in JSON format ONLY:
{{
  "defect_type": "hotspot" | "normal" | "none",
  "risk_score": 0-100,
  "explanation": "Brief description of findings",
  "action": "Recommended action"
}}

Example responses:
- High risk: {{"defect_type": "hotspot", "risk_score": 95, "explanation": "Critical hotspot detected at 58°C delta, bright thermal signature", "action": "URGENT - Dispatch crew immediately"}}
- Normal: {{"defect_type": "normal", "risk_score": 15, "explanation": "Normal operating temperature, no anomalies detected", "action": "Continue monitoring"}}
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
            
            # Create image part from URL
            image_url = event_data['image_url']
            image_part = Part.from_uri(image_url, mime_type="image/png")
            
            # Generate content
            print(f"\n🤖 Calling Gemini for image: {image_url.split('/')[-1].split('?')[0]}")
            print(f"   temp_delta: {event_data['temp_delta']:.1f}°C")
            
            response = self.model.generate_content([prompt, image_part])
            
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
            
            print(f"   ✅ Result: {result['defect_type']} (risk: {result['risk_score']})")
            
            return result
            
        except Exception as e:
            print(f"   ❌ Error calling Gemini: {e}")
            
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
                'action': 'Manual review required'
            }


if __name__ == "__main__":
    # Test the detector
    print("🧪 Testing Gemini Hotspot Detector...\n")
    
    detector = GeminiHotspotDetector()
    
    # Test with sample hotspot event
    test_event = {
        'event_id': 'test-123',
        'drone_id': 'GRID-001',
        'ts': 1735689231000,
        'lat': 40.7580,
        'lon': -73.9855,
        'ambient_temp': 22.0,
        'max_temp': 58.5,
        'temp_delta': 36.5,
        'image_url': 'https://storage.googleapis.com/wp-ai-bucket/photos/thermal_images/wpi_12.png'
    }
    
    # Note: This will fail without a valid signed URL, but tests the structure
    print("\nTest event:")
    print(json.dumps(test_event, indent=2))
    
    print("\nPrompt:")
    print(detector.create_prompt(test_event))
