"""
AI Detection Consumer - Read enriched events, call Gemini, write to anomalies topic
"""

import os
import json
import time
from confluent_kafka import Consumer, Producer, KafkaError
from dotenv import load_dotenv
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_integration.gemini_detector_v2 import GeminiHotspotDetector

load_dotenv()


class AIDetectionConsumer:
    """
    Consumer that:
    1. Reads from gridpulse.enriched
    2. Filters events with temp_delta > 25
    3. Calls Gemini for hotspot detection
    4. Writes results to gridpulse.anomalies
    """
    
    def __init__(self):
        """Initialize consumer, producer, and AI detector"""
        
        # Kafka consumer config
        consumer_config = {
            'bootstrap.servers': os.getenv('KAFKA_BOOTSTRAP_SERVERS'),
            'security.protocol': 'SASL_SSL',
            'sasl.mechanisms': 'PLAIN',
            'sasl.username': os.getenv('KAFKA_API_KEY'),
            'sasl.password': os.getenv('KAFKA_API_SECRET'),
            'group.id': 'ai-detection-consumer-v2',  # New group to read from beginning
            'auto.offset.reset': 'earliest',  # Read all events including recent ones
            'enable.auto.commit': True
        }
        
        # Kafka producer config
        producer_config = {
            'bootstrap.servers': os.getenv('KAFKA_BOOTSTRAP_SERVERS'),
            'security.protocol': 'SASL_SSL',
            'sasl.mechanisms': 'PLAIN',
            'sasl.username': os.getenv('KAFKA_API_KEY'),
            'sasl.password': os.getenv('KAFKA_API_SECRET'),
            'client.id': 'ai-detection-producer'
        }
        
        self.consumer = Consumer(consumer_config)
        self.producer = Producer(producer_config)
        
        self.input_topic = os.getenv('KAFKA_TOPIC_FRAMES', 'gridpulse.frames')  # Changed to frames (JSON)
        self.output_topic = os.getenv('KAFKA_TOPIC_ANOMALIES', 'gridpulse.anomalies')
        
        # Initialize Gemini detector
        self.detector = GeminiHotspotDetector()
        
        # Statistics
        self.events_processed = 0
        self.hotspots_detected = 0
        self.ai_calls_made = 0
        
        print(f"\n✅ AI Detection Consumer initialized")
        print(f"   Input:  {self.input_topic} (JSON format)")
        print(f"   Output: {self.output_topic}")
        print(f"   Note: ALL images sent to Gemini for analysis")
        print(f"   Gemini decides hotspots based on actual image content!\n")
    
    def delivery_callback(self, err, msg):
        """Callback for message delivery"""
        if err:
            print(f'❌ Kafka delivery failed: {err}')
    
    def process_event(self, event):
        """
        Process a single enriched event
        
        Args:
            event (dict): Enriched event from gridpulse.enriched
        
        Returns:
            bool: True if anomaly detected and published
        """
        
        self.events_processed += 1
        
        # Calculate temp_delta (since we're reading from frames, not enriched)
        ambient_temp = event.get('ambient_temp', 0)
        max_temp = event.get('max_temp', 0)
        temp_delta = max_temp - ambient_temp
        
        # Add temp_delta to event for Gemini
        event['temp_delta'] = temp_delta
        
        # NO FILTERING - Send ALL images to Gemini AI for analysis
        # Let Gemini decide based on actual image content, not temperature!
        
        image_name = event.get('image_name', 'unknown')
        print(f"\n{'▶'*35}")
        print(f"📊 Processing Event #{self.events_processed}")
        print(f"   Image: {image_name}")
        print(f"   Temp Delta: {temp_delta:.1f}°C")
        print(f"{'▶'*35}")
        
        # Call Gemini for AI detection
        self.ai_calls_made += 1
        result = self.detector.detect_hotspot(event)
        
        # Track hotspots
        if result.get('is_hotspot', False):
            self.hotspots_detected += 1
            print(f"\n🚨 HOTSPOT #{self.hotspots_detected} CONFIRMED!")
        
        # Publish ALL results to anomalies topic (ROLLED BACK)
        print(f"📤 Publishing to {self.output_topic}...")
        result_json = json.dumps(result)
        self.producer.produce(
            topic=self.output_topic,
            key=result['event_id'],
            value=result_json,
            callback=self.delivery_callback
        )
        self.producer.poll(0)
        print(f"✅ Published successfully\n")
        
        return True
    
    def run(self, max_events=None):
        """
        Run the AI detection consumer
        
        Args:
            max_events (int): Maximum events to process (None = unlimited)
        """
        
        self.consumer.subscribe([self.input_topic])
        
        print("🎬 Starting AI Detection Consumer...")
        print("   Waiting for enriched events...\n")
        
        try:
            event_count = 0
            
            while True:
                if max_events and event_count >= max_events:
                    print(f"\n✅ Processed {max_events} events, stopping...")
                    break
                
                msg = self.consumer.poll(timeout=5.0)
                
                if msg is None:
                    continue
                
                if msg.error():
                    if msg.error().code() == KafkaError._PARTITION_EOF:
                        continue
                    else:
                        print(f"❌ Error: {msg.error()}")
                        continue
                
                # Parse event
                try:
                    event_value = msg.value()
                    if isinstance(event_value, bytes):
                        event = json.loads(event_value.decode('utf-8'))
                    else:
                        event = json.loads(str(event_value))
                except Exception as e:
                    print(f"⚠️  Failed to parse event: {e}")
                    continue
                    continue
                
                # Process event
                self.process_event(event)
                event_count += 1
                
                # Print stats every 20 events
                if event_count % 20 == 0:
                    self.print_stats()
        
        except KeyboardInterrupt:
            print("\n\n⚠️  Consumer interrupted by user")
        
        finally:
            self.consumer.close()
            self.producer.flush()
            self.print_stats()
    
    def print_stats(self):
        """Print processing statistics"""
        print(f"\n{'='*60}")
        print(f"📊 Statistics:")
        print(f"   Events Processed: {self.events_processed}")
        print(f"   AI Calls Made: {self.ai_calls_made}")
        print(f"   Hotspots Detected: {self.hotspots_detected}")
        if self.ai_calls_made > 0:
            print(f"   Detection Rate: {(self.hotspots_detected/self.ai_calls_made)*100:.1f}%")
        print(f"{'='*60}\n")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='AI Detection Consumer')
    parser.add_argument('--max-events', type=int, help='Maximum events to process')
    
    args = parser.parse_args()
    
    consumer = AIDetectionConsumer()
    consumer.run(max_events=args.max_events)
