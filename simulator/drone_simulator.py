#!/usr/bin/env python3
"""
GridPulse AI - Drone Simulator
Main simulator script that orchestrates event generation and Kafka publishing
"""

import os
import sys
import time
import argparse
import yaml
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from simulator.gcs_helper import GCSHelper
from simulator.event_generator import EventGenerator
from simulator.kafka_producer import KafkaEventProducer

load_dotenv()


class DroneSimulator:
    """Main simulator orchestrator"""
    
    def __init__(self, config_path=None):
        """
        Initialize simulator
        
        Args:
            config_path (str): Path to YAML configuration file
        """
        # Load configuration
        self.config = self._load_config(config_path)
        
        # Initialize components
        print("🚀 Initializing GridPulse AI Drone Simulator...")
        
        print("📡 Connecting to GCS...")
        self.gcs_helper = GCSHelper()
        
        print("🎲 Initializing event generator...")
        self.event_generator = EventGenerator(
            hotspot_probability=self.config['simulator']['hotspot_probability'],
            hotspot_image=self.config['simulator']['hotspot_image']
        )
        
        print("📤 Connecting to Kafka...")
        self.kafka_producer = KafkaEventProducer()
        
        # Generate signed URLs for all images upfront
        print("🔐 Generating signed URLs for all images...")
        self.image_urls = self.gcs_helper.get_all_image_urls()
        valid_urls = len([u for u in self.image_urls.values() if u])
        print(f"✅ Generated {valid_urls}/{len(self.image_urls)} signed URLs")
        
        if valid_urls == 0:
            raise RuntimeError("Failed to generate any signed URLs. Check GCS configuration.")
        
        print("\n✨ Simulator ready!\n")
    
    def _load_config(self, config_path):
        """Load configuration from YAML file"""
        if not config_path:
            config_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                'config',
                'simulator_config.yaml'
            )
        
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        
        return config
    
    def run(self, runtime_seconds=None, event_rate=None):
        """
        Run the simulator
        
        Args:
            runtime_seconds (int): Override runtime from config
            event_rate (int): Override event rate from config
        """
        # Use provided values or fall back to config
        runtime = runtime_seconds or self.config['simulator']['runtime_seconds']
        rate = event_rate or self.config['simulator']['event_rate']
        drone_id = self.config['simulator']['drone_id']
        
        # Calculate timing
        total_events = runtime * rate
        delay_between_events = 1.0 / rate
        
        print(f"🎬 Starting simulation:")
        print(f"   Duration: {runtime} seconds")
        print(f"   Event Rate: {rate} events/second")
        print(f"   Total Events: {total_events}")
        print(f"   Drone ID: {drone_id}")
        print(f"\n{'='*60}\n")
        
        start_time = time.time()
        events_sent = 0
        
        try:
            for i in range(total_events):
                # Generate event
                event = self.event_generator.generate_event(
                    image_url_map=self.image_urls,
                    drone_id=drone_id
                )
                
                # Send to Kafka
                success = self.kafka_producer.send_event(event)
                
                if success:
                    events_sent += 1
                    
                    # Print event details (if enabled)
                    if self.config['logging']['show_events'] and (i % 5 == 0):  # Every 5th event
                        temp_delta = event['max_temp'] - event['ambient_temp']
                        hotspot_indicator = "🔥" if temp_delta > 25 else "✅"
                        print(f"{hotspot_indicator} Event {i+1}/{total_events}: "
                              f"temp_delta={temp_delta:.1f}°C, "
                              f"location=({event['lat']}, {event['lon']})")
                
                # Sleep to maintain event rate
                time.sleep(delay_between_events)
            
            # Flush remaining messages
            self.kafka_producer.flush()
            
            # Calculate statistics
            elapsed_time = time.time() - start_time
            actual_rate = events_sent / elapsed_time if elapsed_time > 0 else 0
            
            print(f"\n{'='*60}")
            print(f"\n✅ Simulation Complete!")
            print(f"\n📊 Statistics:")
            print(f"   Events Sent: {events_sent}/{total_events}")
            print(f"   Elapsed Time: {elapsed_time:.2f} seconds")
            print(f"   Actual Rate: {actual_rate:.2f} events/second")
            
            kafka_stats = self.kafka_producer.get_stats()
            print(f"   Success Rate: {kafka_stats['success_rate']:.1f}%")
            print(f"\n{'='*60}\n")
            
        except KeyboardInterrupt:
            print("\n\n⚠️  Simulation interrupted by user")
            self.kafka_producer.flush()
        
        except Exception as e:
            print(f"\n\n❌ Error during simulation: {e}")
            raise
        
        finally:
            self.kafka_producer.close()
    
    def test_connection(self):
        """Test connections to GCS and Kafka"""
        print("🧪 Testing connections...\n")
        
        # Test GCS
        print("1. Testing GCS connection...")
        try:
            test_url = self.gcs_helper.generate_signed_url("wpi_1.png")
            print(f"   ✅ GCS connection successful")
            print(f"   Sample URL: {test_url[:80]}...\n")
        except Exception as e:
            print(f"   ❌ GCS connection failed: {e}\n")
            return False
        
        # Test Kafka
        print("2. Testing Kafka connection...")
        try:
            test_event = {
                "event_id": "test-connection",
                "drone_id": "GRID-TEST",
                "ts": int(time.time() * 1000),
                "lat": 40.7580,
                "lon": -73.9855,
                "ambient_temp": 22.0,
                "max_temp": 25.0,
                "image_url": test_url
            }
            
            self.kafka_producer.send_event(test_event)
            self.kafka_producer.flush(timeout=10)
            
            print(f"   ✅ Kafka connection successful\n")
        except Exception as e:
            print(f"   ❌ Kafka connection failed: {e}\n")
            return False
        
        print("✅ All connections successful!\n")
        return True


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='GridPulse AI Drone Simulator')
    parser.add_argument('--runtime', type=int, help='Runtime in seconds (default: from config)')
    parser.add_argument('--rate', type=int, help='Event rate per second (default: from config)')
    parser.add_argument('--config', type=str, help='Path to config file (default: config/simulator_config.yaml)')
    parser.add_argument('--test', action='store_true', help='Test connections only')
    
    args = parser.parse_args()
    
    try:
        # Initialize simulator
        simulator = DroneSimulator(config_path=args.config)
        
        if args.test:
            # Test mode
            simulator.test_connection()
        else:
            # Run simulation
            simulator.run(runtime_seconds=args.runtime, event_rate=args.rate)
    
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
