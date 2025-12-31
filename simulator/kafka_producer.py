"""
Kafka Producer - Send events to Confluent Kafka
"""

import os
import json
from confluent_kafka import Producer
from dotenv import load_dotenv

load_dotenv()


class KafkaEventProducer:
    """Kafka producer for sending drone events to Confluent Cloud"""
    
    def __init__(self):
        """Initialize Kafka producer with Confluent Cloud configuration"""
        
        # Load configuration from .env
        bootstrap_servers = os.getenv('KAFKA_BOOTSTRAP_SERVERS')
        api_key = os.getenv('KAFKA_API_KEY')
        api_secret = os.getenv('KAFKA_API_SECRET')
        
        if not all([bootstrap_servers, api_key, api_secret]):
            raise ValueError("Missing Kafka configuration in .env file")
        
        # Confluent Cloud configuration
        self.config = {
            'bootstrap.servers': bootstrap_servers,
            'security.protocol': 'SASL_SSL',
            'sasl.mechanisms': 'PLAIN',
            'sasl.username': api_key,
            'sasl.password': api_secret,
            'client.id': 'gridpulse-simulator',
            # Performance tuning
            'compression.type': 'snappy',
            'linger.ms': 10,  # Small batch delay for demo
            'acks': 1  # Wait for leader acknowledgment
        }
        
        # Create producer
        self.producer = Producer(self.config)
        
        # Topic name
        self.topic = os.getenv('KAFKA_TOPIC_FRAMES', 'gridpulse.frames')
        
        # Statistics
        self.sent_count = 0
        self.error_count = 0
    
    def delivery_callback(self, err, msg):
        """
        Callback for message delivery reports
        
        Args:
            err: Error if delivery failed
            msg: Message object
        """
        if err:
            self.error_count += 1
            print(f'❌ Message delivery failed: {err}')
        else:
            self.sent_count += 1
            # Only print every 10th message to avoid spam
            if self.sent_count % 10 == 0:
                print(f'✅ Sent {self.sent_count} events to {msg.topic()} [partition {msg.partition()}]')
    
    def send_event(self, event):
        """
        Send a single event to Kafka
        
        Args:
            event (dict): Event data
        
        Returns:
            bool: True if queued successfully
        """
        try:
            # Serialize event to JSON
            event_json = json.dumps(event)
            
            # Send to Kafka (async)
            self.producer.produce(
                topic=self.topic,
                key=event['event_id'],  # Use event_id as key for partitioning
                value=event_json,
                callback=self.delivery_callback
            )
            
            # Trigger delivery reports
            self.producer.poll(0)
            
            return True
            
        except Exception as e:
            print(f"❌ Error sending event: {e}")
            self.error_count += 1
            return False
    
    def flush(self, timeout=30):
        """
        Wait for all messages to be delivered
        
        Args:
            timeout (int): Timeout in seconds
        
        Returns:
            int: Number of messages still in queue
        """
        print(f"\n⏳ Flushing producer (waiting for all messages to be delivered)...")
        remaining = self.producer.flush(timeout)
        
        if remaining > 0:
            print(f"⚠️  Warning: {remaining} messages were not delivered within timeout")
        else:
            print(f"✅ All messages delivered successfully!")
        
        return remaining
    
    def get_stats(self):
        """
        Get producer statistics
        
        Returns:
            dict: Statistics
        """
        return {
            'sent': self.sent_count,
            'errors': self.error_count,
            'success_rate': (self.sent_count / (self.sent_count + self.error_count) * 100) 
                           if (self.sent_count + self.error_count) > 0 else 0
        }
    
    def close(self):
        """Close the producer and flush remaining messages"""
        self.flush()
        print(f"\n📊 Final Statistics:")
        stats = self.get_stats()
        print(f"   Sent: {stats['sent']}")
        print(f"   Errors: {stats['errors']}")
        print(f"   Success Rate: {stats['success_rate']:.1f}%")


if __name__ == "__main__":
    # Test the Kafka producer
    print("Testing Kafka Producer...")
    
    producer = KafkaEventProducer()
    
    # Create a test event
    test_event = {
        "event_id": "test-123",
        "drone_id": "GRID-001",
        "ts": 1735689231000,
        "lat": 40.7580,
        "lon": -73.9855,
        "ambient_temp": 22.0,
        "max_temp": 45.5,
        "image_url": "https://storage.googleapis.com/wp-ai-bucket/photos/thermal_images/wpi_1.png"
    }
    
    print("\nSending test event...")
    success = producer.send_event(test_event)
    
    if success:
        print("✅ Test event queued successfully")
    
    # Close producer
    producer.close()
