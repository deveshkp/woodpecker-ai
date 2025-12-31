#!/usr/bin/env python3
"""
Quick Kafka Consumer Test - Verify events in gridpulse.frames topic
"""

import os
import json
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
    'group.id': 'test-consumer-group',
    'auto.offset.reset': 'earliest'  # Read from beginning
}

consumer = Consumer(config)
topic = os.getenv('KAFKA_TOPIC_FRAMES', 'gridpulse.frames')

print(f"🔍 Consuming from topic: {topic}")
print("   Reading last 10 messages...\n")

consumer.subscribe([topic])

messages = []
try:
    for i in range(10):
        msg = consumer.poll(timeout=5.0)
        
        if msg is None:
            continue
        
        if msg.error():
            if msg.error().code() == KafkaError._PARTITION_EOF:
                print("   Reached end of partition")
                break
            else:
                print(f"   Error: {msg.error()}")
                break
        
        # Parse message
        event = json.loads(msg.value().decode('utf-8'))
        messages.append(event)
        
        temp_delta = event['max_temp'] - event['ambient_temp']
        hotspot = "🔥" if temp_delta > 25 else "✅"
        
        print(f"{hotspot} Event {i+1}:")
        print(f"   Event ID: {event['event_id']}")
        print(f"   Drone: {event['drone_id']}")
        print(f"   Location: ({event['lat']}, {event['lon']})")
        print(f"   Temps: ambient={event['ambient_temp']}°C, max={event['max_temp']}°C, delta={temp_delta:.1f}°C")
        print(f"   Image: .../{event['image_url'].split('/')[-1].split('?')[0]}")
        print()

except KeyboardInterrupt:
    pass
finally:
    consumer.close()

print(f"\n✅ Successfully read {len(messages)} messages from Kafka!")
