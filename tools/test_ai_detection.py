#!/usr/bin/env python3
"""
End-to-End Test: Simulator → Enrichment → AI Detection
"""

import os
import sys
import time
import json
from confluent_kafka import Consumer, KafkaError
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_integration.gemini_detector import GeminiHotspotDetector

load_dotenv()

def test_gemini_with_real_event():
    """Test Gemini with a real event from Kafka"""
    
    print("🧪 End-to-End AI Detection Test")
    print("=" * 60)
    
    # Step 1: Get a hotspot event from enriched topic
    print("\n📥 Step 1: Reading hotspot event from gridpulse.enriched...")
    
    config = {
        'bootstrap.servers': os.getenv('KAFKA_BOOTSTRAP_SERVERS'),
        'security.protocol': 'SASL_SSL',
        'sasl.mechanisms': 'PLAIN',
        'sasl.username': os.getenv('KAFKA_API_KEY'),
        'sasl.password': os.getenv('KAFKA_API_SECRET'),
        'group.id': 'ai-test-consumer',
        'auto.offset.reset': 'earliest'
    }
    
    consumer = Consumer(config)
    consumer.subscribe(['gridpulse.enriched'])
    
    hotspot_event = None
    events_checked = 0
    
    print("   Searching for hotspot event (temp_delta > 25)...")
    
    while events_checked < 100:  # Check up to 100 events
        msg = consumer.poll(timeout=5.0)
        
        if msg is None:
            break
        
        if msg.error():
            if msg.error().code() == KafkaError._PARTITION_EOF:
                break
            continue
        
        event = json.loads(msg.value().decode('utf-8'))
        events_checked += 1
        
        temp_delta = event.get('temp_delta', 0)
        
        if temp_delta > 25:
            hotspot_event = event
            print(f"   ✅ Found hotspot event: temp_delta={temp_delta:.1f}°C")
            break
    
    consumer.close()
    
    if not hotspot_event:
        print("   ⚠️  No hotspot events found. Run simulator to generate data.")
        return False
    
    # Step 2: Call Gemini
    print(f"\n🤖 Step 2: Calling Gemini for AI detection...")
    print(f"   Event ID: {hotspot_event['event_id']}")
    print(f"   Image: {hotspot_event['image_url'].split('/')[-1].split('?')[0]}")
    print(f"   temp_delta: {hotspot_event['temp_delta']:.1f}°C")
    
    detector = GeminiHotspotDetector()
    result = detector.detect_hotspot(hotspot_event)
    
    # Step 3: Display results
    print(f"\n📊 Step 3: AI Detection Results:")
    print("=" * 60)
    print(f"Defect Type:  {result['defect_type']}")
    print(f"Risk Score:   {result['risk_score']}/100")
    print(f"Explanation:  {result['explanation']}")
    print(f"Action:       {result['action']}")
    print("=" * 60)
    
    if result['risk_score'] > 80:
        print("\n🚨 HIGH RISK ANOMALY DETECTED!")
    elif result['defect_type'] == 'hotspot':
        print("\n⚠️  Hotspot detected")
    else:
        print("\n✅ Analysis complete")
    
    return True


if __name__ == "__main__":
    success = test_gemini_with_real_event()
    sys.exit(0 if success else 1)
