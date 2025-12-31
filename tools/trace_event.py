#!/usr/bin/env python3
"""
Trace a specific event UUID across all Kafka topics
"""

import os
import sys
import json
from confluent_kafka import Consumer, KafkaError
from dotenv import load_dotenv

load_dotenv()

def trace_event(event_id):
    """Trace an event across all topics"""
    
    config = {
        'bootstrap.servers': os.getenv('KAFKA_BOOTSTRAP_SERVERS'),
        'security.protocol': 'SASL_SSL',
        'sasl.mechanisms': 'PLAIN',
        'sasl.username': os.getenv('KAFKA_API_KEY'),
        'sasl.password': os.getenv('KAFKA_API_SECRET'),
        'group.id': f'trace-{event_id}',
        'auto.offset.reset': 'earliest'
    }
    
    topics = ['gridpulse.frames', 'gridpulse.anomalies']
    
    print("=" * 80)
    print(f"🔍 TRACING EVENT: {event_id}")
    print("=" * 80)
    print()
    
    for topic in topics:
        print(f"📡 Searching in topic: {topic}")
        print("-" * 80)
        
        consumer = Consumer(config)
        consumer.subscribe([topic])
        
        found = False
        messages_checked = 0
        max_messages = 1000  # Check last 1000 messages
        
        while messages_checked < max_messages:
            msg = consumer.poll(timeout=2.0)
            
            if msg is None:
                break
            
            if msg.error():
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    break
                continue
            
            messages_checked += 1
            
            try:
                data = json.loads(msg.value().decode('utf-8'))
                
                if data.get('event_id') == event_id:
                    found = True
                    print(f"✅ FOUND in {topic}!")
                    print()
                    print(json.dumps(data, indent=2))
                    print()
                    break
                    
            except:
                continue
        
        consumer.close()
        
        if not found:
            print(f"❌ Not found in {topic} (checked {messages_checked} messages)")
        
        print()
    
    print("=" * 80)
    print("🎯 Trace Complete")
    print("=" * 80)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python trace_event.py <event_id>")
        print()
        print("Example:")
        print("  python trace_event.py abc-123-def-456")
        sys.exit(1)
    
    event_id = sys.argv[1]
    trace_event(event_id)
