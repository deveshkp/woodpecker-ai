"""
Event Generator - Generate realistic drone telemetry events
"""

import uuid
import random
import time
from datetime import datetime


class EventGenerator:
    """Generate realistic drone telemetry events with hotspot simulation"""
    
    def __init__(self, hotspot_probability=0.15, hotspot_image="wpi_12.png"):
        """
        Initialize event generator
        
        Args:
            hotspot_probability (float): Probability of random hotspot (0.0-1.0)
            hotspot_image (str): Designated hotspot image for testing
        """
        self.hotspot_probability = hotspot_probability
        self.hotspot_image = hotspot_image
        
        # Flight path simulation (simulate drone flying along power lines)
        # Starting point near New York area
        self.start_lat = 40.7580
        self.start_lon = -73.9855
        self.current_lat = self.start_lat
        self.current_lon = self.start_lon
        
        # Movement parameters (simulate realistic flight)
        self.lat_increment = 0.0001  # ~11 meters per step
        self.lon_increment = 0.0001
        
        # Image cycling - 1-to-1 mapping with 34 images
        self.image_index = 1
        self.total_images = 34
        
        # No hardcoded hotspot list - let Gemini AI decide based on actual image content!
    
    def _get_next_coordinates(self):
        """
        Generate next GPS coordinates (simulate drone movement)
        
        Returns:
            tuple: (lat, lon)
        """
        # Add some randomness to simulate realistic flight path
        self.current_lat += self.lat_increment + random.uniform(-0.00005, 0.00005)
        self.current_lon += self.lon_increment + random.uniform(-0.00005, 0.00005)
        
        return round(self.current_lat, 6), round(self.current_lon, 6)
    
    def _get_next_image(self):
        """
        Get next image filename in sequence
        
        Returns:
            str: Image filename (e.g., 'wpi_12.png')
        """
        image_name = f"wpi_{self.image_index}.png"
        self.image_index = (self.image_index % self.total_images) + 1
        return image_name
    
    def _generate_temperatures(self, image_name, force_hotspot=False):
        """
        Generate ambient and max temperatures - MODERATE DELTAS for all images
        Let Gemini AI determine actual hotspots based on image content!
        
        Args:
            image_name (str): Image filename
            force_hotspot (bool): Force hotspot conditions for testing
        
        Returns:
            tuple: (ambient_temp, max_temp)
        """
        # Normal ambient temperature range (20-30°C)
        ambient_temp = round(random.uniform(20.0, 30.0), 1)
        
        if force_hotspot:
            # Testing: force high temperature
            temp_delta = random.uniform(30.0, 50.0)
        else:
            # All images get moderate temperature delta (15-35°C)
            # This triggers AI analysis for all images (threshold is 25°C)
            # Gemini will determine which are actual hotspots based on visual content
            temp_delta = random.uniform(15.0, 35.0)
        
        max_temp = round(ambient_temp + temp_delta, 1)
        return ambient_temp, max_temp
    
    def generate_event(self, image_url_map, drone_id="GRID-001", force_hotspot=False):
        """
        Generate a single drone telemetry event
        
        Args:
            image_url_map (dict): Mapping of image filename to signed URL
            drone_id (str): Drone identifier
            force_hotspot (bool): Force hotspot conditions for testing
        
        Returns:
            dict: Event data matching gridpulse.frames schema
        """
        # Generate unique event ID
        event_id = str(uuid.uuid4())
        
        # Get next coordinates
        lat, lon = self._get_next_coordinates()
        
        # Get next image
        image_name = self._get_next_image()
        image_url = image_url_map.get(image_name)
        
        if not image_url:
            raise ValueError(f"No signed URL found for {image_name}")
        
        # Generate temperatures
        ambient_temp, max_temp = self._generate_temperatures(image_name, force_hotspot)
        
        # Create event with image_name for tracking
        event = {
            "event_id": event_id,
            "drone_id": drone_id,
            "ts": int(time.time() * 1000),  # Milliseconds since epoch
            "lat": lat,
            "lon": lon,
            "ambient_temp": ambient_temp,
            "max_temp": max_temp,
            "image_url": image_url,
            "image_name": image_name  # Added for 1-to-1 tracking
        }
        
        return event
    
    def reset_position(self):
        """Reset drone to starting position"""
        self.current_lat = self.start_lat
        self.current_lon = self.start_lon
        self.image_index = 1


if __name__ == "__main__":
    # Test the event generator
    print("Testing Event Generator...")
    
    # Create mock image URL map
    mock_urls = {f"wpi_{i}.png": f"https://storage.googleapis.com/wp-ai-bucket/photos/thermal_images/wpi_{i}.png" 
                 for i in range(1, 35)}
    
    generator = EventGenerator(hotspot_probability=0.15)
    
    # Generate 5 test events
    print("\nGenerating 5 test events:")
    for i in range(5):
        event = generator.generate_event(mock_urls)
        temp_delta = event['max_temp'] - event['ambient_temp']
        print(f"\nEvent {i+1}:")
        print(f"  Event ID: {event['event_id']}")
        print(f"  Location: ({event['lat']}, {event['lon']})")
        print(f"  Ambient: {event['ambient_temp']}°C, Max: {event['max_temp']}°C, Delta: {temp_delta:.1f}°C")
        print(f"  Image: {event['image_url'].split('/')[-1].split('?')[0]}")
        print(f"  Hotspot: {'YES' if temp_delta > 25 else 'NO'}")
