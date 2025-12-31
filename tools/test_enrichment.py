#!/usr/bin/env python3
"""
Test Enrichment Pipeline - Verify temp_delta calculation
"""

import os
import json
import time
from confluent_kafka import Consumer, KafkaError
from dotenv import load_dotenv

load_dotenv()

# Kafka configuration
config = {
    'bootstrap.servers': os.getenv('KAFKA_BOOTSTRAP_SERVERS'),
    'security.protocol': 'SASL_SSL',
    'sasl.mechanisms': 'PLAIN',
    'sasl.username': os.getenv('KAFKA_API_KEY'),
    'sasl.password': os.getenv('KAFKA_API_SECRET'),
    'group.id': 'enrichment-test-consumer',
    'auto.offset.reset': 'latest'  # Read only new messages
}

consumer = Consumer(config)
topic = os.getenv('KAFKA_TOPIC_ENRICHED', 'gridpulse.enriched')

print("🧪 Testing Enrichment Pipeline")
print("=" * 60)
print(f"\n📊 Consuming from topic: {topic}")
print("   Waiting for enriched events...\n")

consumer.subscribe([topic])

messages_tested = 0
correct_calculations = 0
incorrect_calculations = 0

try:
    print("⏳ Listening for events (press Ctrl+C to stop)...\n")
    
    while messages_tested < 20:  # Test 20 messages
        msg = consumer.poll(timeout=10.0)
        
        if msg is None:
            print("   ⏱️  No messages yet, waiting...")
            continue
        
        if msg.error():
            if msg.error().code() == KafkaError._PARTITION_EOF:
                print("   Reached end of partition")
                continue
            else:
                print(f"   ❌ Error: {msg.error()}")
                continue
        
        # Parse message
        event = json.loads(msg.value().decode('utf-8'))
        messages_tested += 1
        
        # Verify temp_delta calculation
        expected_delta = event['max_temp'] - event['ambient_temp']
        actual_delta = event.get('temp_delta', None)
        
        if actual_delta is None:
            print(f"❌ Event {messages_tested}: Missing temp_delta field!")
            incorrect_calculations += 1
            continue
        
        # Check if calculation is correct (within 0.1 tolerance)
        is_correct = abs(actual_delta - expected_delta) < 0.1
        
        if is_correct:
            correct_calculations += 1
            status = "🔥 HOTSPOT" if actual_delta > 25 else "✅ NORMAL"
            print(f"{status} Event {messages_tested}:")
            print(f"   Event ID: {event['event_id'][:8]}...")
            print(f"   Ambient: {event['ambient_temp']}°C, Max: {event['max_temp']}°C")
            print(f"   temp_delta: {actual_delta:.1f}°C (expected: {expected_delta:.1f}°C) ✅")
        else:
            incorrect_calculations += 1
            print(f"❌ Event {messages_tested}: Incorrect calculation!")
            print(f"   Expected: {expected_delta:.1f}°C, Got: {actual_delta:.1f}°C")
        
        print()

except KeyboardInterrupt:
    print("\n\n⚠️  Test interrupted by user")

finally:
    consumer.close()
    
    # Print summary
    print("\n" + "=" * 60)
    print("📊 Test Summary")
    print("=" * 60)
    print(f"Messages Tested: {messages_tested}")
    print(f"Correct Calculations: {correct_calculations}")
    print(f"Incorrect Calculations: {incorrect_calculations}")
    
    if messages_tested > 0:
        success_rate = (correct_calculations / messages_tested) * 100
        print(f"Success Rate: {success_rate:.1f}%")
        
        if success_rate == 100:
            print("\n✅ ENRICHMENT PIPELINE WORKING PERFECTLY!")
        elif success_rate >= 90:
            print("\n⚠️  Enrichment mostly working, but some errors detected")
        else:
            print("\n❌ Enrichment pipeline has issues, please check Flink logs")
    else:
        print("\n⚠️  No messages received. Make sure:")
        print("   1. Flink enrichment statement is RUNNING")
        print("   2. Simulator is sending data to gridpulse.frames")
        print("   3. Topic 'gridpulse.enriched' exists")
    
    print("\n" + "=" * 60)
