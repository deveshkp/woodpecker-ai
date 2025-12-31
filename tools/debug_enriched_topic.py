#!/usr/bin/env python3
"""
Debug: Check what's actually in gridpulse.enriched topic
"""

import os
from confluent_kafka import Consumer, KafkaError
from dotenv import load_dotenv

load_dotenv()

config = {
    'bootstrap.servers': os.getenv('KAFKA_BOOTSTRAP_SERVERS'),
    'security.protocol': 'SASL_SSL',
    'sasl.mechanisms': 'PLAIN',
    'sasl.username': os.getenv('KAFKA_API_KEY'),
    'sasl.password': os.getenv('KAFKA_API_SECRET'),
    'group.id': 'debug-consumer',
    'auto.offset.reset': 'earliest'
}

consumer = Consumer(config)
consumer.subscribe(['gridpulse.enriched'])

print("🔍 Checking gridpulse.enriched topic...")
print("Reading first 5 messages:\n")

for i in range(5):
    msg = consumer.poll(timeout=10.0)
    
    if msg is None:
        print(f"Message {i+1}: No message (timeout)")
        continue
    
    if msg.error():
        print(f"Message {i+1}: Error - {msg.error()}")
        continue
    
    print(f"\n{'='*60}")
    print(f"Message {i+1}:")
    print(f"{'='*60}")
    print(f"Key: {msg.key()}")
    print(f"Value type: {type(msg.value())}")
    print(f"Value length: {len(msg.value()) if msg.value() else 0} bytes")
    print(f"First 100 bytes (raw): {msg.value()[:100] if msg.value() else 'None'}")
    
    # Try to decode
    try:
        decoded = msg.value().decode('utf-8')
        print(f"✅ UTF-8 decoded: {decoded[:200]}...")
    except Exception as e:
        print(f"❌ UTF-8 decode failed: {e}")
    
    # Try as JSON
    try:
        import json
        data = json.loads(msg.value().decode('utf-8'))
        print(f"✅ JSON parsed successfully")
        print(f"Fields: {list(data.keys())}")
    except Exception as e:
        print(f"❌ JSON parse failed: {e}")

consumer.close()
print("\n✅ Debug complete!")
