"""
Unit tests for Event Generator
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from simulator.event_generator import EventGenerator


def test_uuid_generation():
    """Test that each event has a unique UUID"""
    mock_urls = {f"wpi_{i}.png": f"https://example.com/wpi_{i}.png" for i in range(1, 35)}
    generator = EventGenerator()
    
    event_ids = set()
    for _ in range(10):
        event = generator.generate_event(mock_urls)
        assert 'event_id' in event
        assert event['event_id'] not in event_ids, "Duplicate event_id found!"
        event_ids.add(event['event_id'])
    
    print("✅ UUID generation test passed")


def test_temperature_logic():
    """Test temperature generation logic"""
    mock_urls = {f"wpi_{i}.png": f"https://example.com/wpi_{i}.png" for i in range(1, 35)}
    generator = EventGenerator(hotspot_probability=0.0)  # No random hotspots
    
    # Test normal event
    event = generator.generate_event(mock_urls, force_hotspot=False)
    temp_delta = event['max_temp'] - event['ambient_temp']
    assert temp_delta < 25, f"Normal event should have temp_delta < 25, got {temp_delta}"
    
    # Test forced hotspot
    event = generator.generate_event(mock_urls, force_hotspot=True)
    temp_delta = event['max_temp'] - event['ambient_temp']
    assert temp_delta > 25, f"Hotspot event should have temp_delta > 25, got {temp_delta}"
    
    print("✅ Temperature logic test passed")


def test_hotspot_image():
    """Test that wpi_12.png always triggers hotspot"""
    mock_urls = {f"wpi_{i}.png": f"https://example.com/wpi_{i}.png" for i in range(1, 35)}
    generator = EventGenerator(hotspot_probability=0.0, hotspot_image="wpi_12.png")
    
    # Generate events until we hit wpi_12.png
    for _ in range(50):
        event = generator.generate_event(mock_urls)
        if "wpi_12.png" in event['image_url']:
            temp_delta = event['max_temp'] - event['ambient_temp']
            assert temp_delta > 25, f"wpi_12.png should always be hotspot, got temp_delta={temp_delta}"
            print(f"✅ Hotspot image test passed (temp_delta={temp_delta:.1f}°C)")
            return
    
    print("⚠️  Warning: wpi_12.png not encountered in 50 events")


def test_event_schema():
    """Test that events match the expected schema"""
    mock_urls = {f"wpi_{i}.png": f"https://example.com/wpi_{i}.png" for i in range(1, 35)}
    generator = EventGenerator()
    
    event = generator.generate_event(mock_urls)
    
    # Check required fields
    required_fields = ['event_id', 'drone_id', 'ts', 'lat', 'lon', 'ambient_temp', 'max_temp', 'image_url']
    for field in required_fields:
        assert field in event, f"Missing required field: {field}"
    
    # Check types
    assert isinstance(event['event_id'], str)
    assert isinstance(event['drone_id'], str)
    assert isinstance(event['ts'], int)
    assert isinstance(event['lat'], float)
    assert isinstance(event['lon'], float)
    assert isinstance(event['ambient_temp'], float)
    assert isinstance(event['max_temp'], float)
    assert isinstance(event['image_url'], str)
    
    print("✅ Event schema test passed")


if __name__ == "__main__":
    print("Running Event Generator Tests...\n")
    
    test_uuid_generation()
    test_temperature_logic()
    test_hotspot_image()
    test_event_schema()
    
    print("\n✅ All tests passed!")
