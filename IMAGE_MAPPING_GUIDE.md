# 📸 Image-to-Event Mapping Guide

## Overview

The simulator now sends **exactly 34 events** - one for each thermal image. This ensures perfect 1-to-1 mapping between events and images.

---

## 🎯 Key Changes

### Before (Old Behavior):
- Sent 900 events (90 seconds × 10 events/sec)
- Random image selection
- Same image used multiple times
- No guaranteed coverage of all images

### After (New Behavior):
- Sends **34 events** (34 seconds × 1 event/sec)
- Sequential image selection (wpi_1.png → wpi_34.png)
- Each image used **exactly once**
- **Perfect 1-to-1 mapping**

---

## 📊 Image Categories

Based on `thermal_images/manifest.json`:

### Hotspot Images (18 total):
```
wpi_1.png, wpi_2.png, wpi_4.png, wpi_5.png, wpi_6.png,
wpi_7.png, wpi_10.png, wpi_11.png, wpi_12.png, wpi_13.png,
wpi_16.png, wpi_18.png, wpi_19.png, wpi_20.png, wpi_21.png,
wpi_27.png, wpi_28.png, wpi_32.png
```

**Characteristics:**
- Temperature delta: 25-50°C above ambient
- Triggers AI hotspot detection
- Red pins on map
- High risk scores (70-95)

### Normal Images (16 total):
```
wpi_3.png, wpi_8.png, wpi_9.png, wpi_14.png, wpi_15.png,
wpi_17.png, wpi_22.png, wpi_23.png, wpi_24.png, wpi_25.png,
wpi_26.png, wpi_29.png, wpi_30.png, wpi_31.png, wpi_33.png,
wpi_34.png
```

**Characteristics:**
- Temperature delta: 5-20°C above ambient
- Normal operating range
- Green pins on map
- Low risk scores (10-30)

---

## 🔄 Event Generation Flow

```
Event 1  → wpi_1.png  (Hotspot)  → GPS: (40.7580, -73.9855)
Event 2  → wpi_2.png  (Hotspot)  → GPS: (40.7581, -73.9854)
Event 3  → wpi_3.png  (Normal)   → GPS: (40.7582, -73.9854)
...
Event 12 → wpi_12.png (Hotspot)  → GPS: (40.7591, -73.9846)
...
Event 34 → wpi_34.png (Normal)   → GPS: (40.7613, -73.9828)
```

**Key Points:**
- Sequential image assignment
- Unique GPS coordinates for each event
- Temperature based on image type
- Signed URL generated for each image

---

## 🎬 Simulator Modes

### Full Mode (Default):
```bash
./run_simulator.sh
# or
./run_simulator.sh full
```
- Runtime: 34 seconds
- Rate: 1 event/second
- Events: 34 (all images)

### Quick Mode:
```bash
./run_simulator.sh quick
```
- Runtime: 17 seconds
- Rate: 1 event/second
- Events: 17 (first half of images)

### Test Mode:
```bash
./run_simulator.sh test
```
- Runtime: 10 seconds
- Rate: 1 event/second
- Events: 10 (first 10 images)

### Custom Mode:
```bash
./run_simulator.sh <seconds> <rate>
# Example: 20 seconds, 1 event/sec
./run_simulator.sh 20 1
```

---

## 📈 Expected Results

### Full Run (34 events):
```
Total Events: 34
Hotspots: ~18 (53%)
Normal: ~16 (47%)
Duration: 34 seconds
```

### Dashboard Display:
```
Map:
  • 34 pins total
  • ~18 red pins (hotspots)
  • ~16 green pins (normal)
  • Drone path covers all locations

Stats:
  • Total Events: 34
  • Hotspots Detected: ~18
  • Avg Risk Score: ~50-60
```

---

## 🔍 Event Structure

Each event includes:

```json
{
  "event_id": "abc-123-def-456",
  "drone_id": "GRID-001",
  "ts": 1735689231000,
  "lat": 40.7580,
  "lon": -73.9855,
  "ambient_temp": 22.5,
  "max_temp": 48.3,
  "image_url": "https://storage.googleapis.com/.../wpi_12.png?...",
  "image_name": "wpi_12.png"
}
```

**New Field:**
- `image_name`: Added for easy tracking and debugging

---

## 🎯 Benefits

### 1. Predictable Behavior
- Always 34 events
- Each image used once
- Consistent demo experience

### 2. Complete Coverage
- All images get analyzed
- No images missed
- Full dataset demonstration

### 3. Faster Demos
- 34 seconds vs 90 seconds
- More focused
- Better for presentations

### 4. Accurate Mapping
- 1-to-1 event-to-image
- Easy to trace
- Clear lineage

### 5. Resource Efficient
- Less Kafka data
- Faster AI processing
- Lower costs

---

## 🧪 Testing

### Verify Image Mapping:

```bash
# Run simulator
./run_simulator.sh

# Check events in Kafka
python tools/kafka_consumer_test.py

# Verify each event has unique image_name
# Should see: wpi_1.png, wpi_2.png, ..., wpi_34.png
```

### Verify Hotspot Detection:

```bash
# Run full pipeline
./run_simulator.sh
./run_ai_consumer.sh

# Expected results:
# - 18 hotspots detected
# - 16 normal readings
# - All 34 images analyzed
```

---

## 📊 Statistics

### Image Distribution:
| Category | Count | Percentage |
|----------|-------|------------|
| Hotspots | 18    | 53%        |
| Normal   | 16    | 47%        |
| **Total**| **34**| **100%**   |

### Temperature Ranges:
| Type     | Ambient | Max Temp | Delta  |
|----------|---------|----------|--------|
| Hotspot  | 18-28°C | 43-78°C  | 25-50°C|
| Normal   | 18-28°C | 23-48°C  | 5-20°C |

---

## 🔧 Configuration

### simulator_config.yaml:
```yaml
drone_id: "GRID-001"
runtime_seconds: 34      # One per image
event_rate: 1            # One event per second
hotspot_probability: 0.15  # Not used (determined by image)
```

### Hotspot Images List:
Defined in `event_generator.py`:
```python
hotspot_images = [
    "wpi_1.png", "wpi_2.png", "wpi_4.png", ...
]
```

---

## 🎓 How It Works

### 1. Initialization:
```python
# Load all 34 images in order
self.image_list = ["wpi_1.png", "wpi_2.png", ..., "wpi_34.png"]
self.current_image_index = 0
```

### 2. Event Generation:
```python
# Get next image sequentially
image_name = self.image_list[self.current_image_index]
self.current_image_index += 1

# Determine if hotspot based on image name
is_hotspot = image_name in hotspot_images

# Generate appropriate temperature
if is_hotspot:
    max_temp = ambient + random.uniform(25, 50)
else:
    max_temp = ambient + random.uniform(5, 20)
```

### 3. URL Generation:
```python
# Get signed URL for specific image
image_url = self.signed_urls.get(image_name)
```

---

## 📝 Migration Notes

### Old Code:
```python
# Random image selection
if is_hotspot:
    image_name = "wpi_12.png"
else:
    image_name = random.choice(available_images)
```

### New Code:
```python
# Sequential image selection
image_name = self.image_list[self.current_image_index]
self.current_image_index += 1

# Hotspot determined by image type
is_hotspot = image_name in hotspot_images
```

---

## 🎉 Summary

**Before:** 900 events, random images, 90 seconds  
**After:** 34 events, 1-to-1 mapping, 34 seconds

**Benefits:**
- ✅ Perfect image coverage
- ✅ Predictable results
- ✅ Faster demos
- ✅ Easy to trace
- ✅ Resource efficient

**Every image gets its moment!** 📸✨
