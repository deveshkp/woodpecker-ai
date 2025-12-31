# 🤖 AI-Driven Hotspot Detection

## Overview

The simulator now uses **Gemini AI to determine hotspots** based on actual thermal image content, not hardcoded lists or random probability.

---

## 🎯 How It Works

### 1. Simulator (Event Generation)
**File:** `simulator/event_generator.py`

**Approach:**
- Generates **34 events** (one per image)
- Sequential mapping: Event N → `wpi_N.png`
- **All images get moderate temperature deltas (15-35°C)**
- No hardcoded hotspot classification
- No random probability

**Temperature Logic:**
```python
# All images: moderate temp_delta (15-35°C)
temp_delta = random.uniform(15.0, 35.0)
max_temp = ambient_temp + temp_delta
```

**Why?**
- Ensures all images are candidates for AI analysis
- Temperature is just a trigger, not a classification
- Real hotspot detection happens in AI layer

---

### 2. AI Consumer (Hotspot Detection)
**File:** `ai_integration/ai_consumer.py`

**Approach:**
- Reads **ALL events** from `gridpulse.frames`
- **No filtering** - every image sent to Gemini
- Gemini analyzes actual thermal image content
- AI determines if hotspot exists and severity

**Processing Logic:**
```python
# NO FILTERING - analyze all images
for event in kafka_stream:
    temp_delta = event['max_temp'] - event['ambient_temp']
    
    # Send to Gemini AI
    result = gemini.detect_hotspot(event)
    
    # Gemini returns:
    # - is_hotspot: true/false
    # - risk_score: 0-100
    # - defect_type: "hotspot" or "normal"
    # - reasoning: AI explanation
```

**Why?**
- AI sees the actual thermal image
- AI can detect visual hotspots (bright spots, heat patterns)
- More accurate than temperature alone
- Learns from real thermal signatures

---

### 3. Gemini AI (Visual Analysis)
**File:** `ai_integration/gemini_detector_v2.py`

**Model:** `gemini-2.5-flash` (multimodal)

**Analysis:**
- Downloads thermal image from GCS
- Analyzes visual content:
  - Bright spots (high heat)
  - Heat distribution patterns
  - Anomalous thermal signatures
  - Equipment condition
- Returns structured detection result

**Prompt:**
```
Analyze this thermal image of power line infrastructure.

Temperature Data:
- Ambient: 22.5°C
- Max Detected: 48.3°C
- Delta: 25.8°C

Determine:
1. Is there a hotspot? (true/false)
2. Risk score (0-100)
3. Defect type
4. Recommended action
```

---

## 📊 Data Flow

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. SIMULATOR                                                    │
│    • Generate 34 events                                         │
│    • Sequential image mapping                                   │
│    • Moderate temp deltas (15-35°C)                            │
│    • No hotspot classification                                  │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│ 2. KAFKA TOPIC: gridpulse.frames                               │
│    {                                                            │
│      "event_id": "abc-123",                                     │
│      "image_url": "https://storage.../wpi_5.png",              │
│      "ambient_temp": 22.5,                                      │
│      "max_temp": 48.3,                                          │
│      "image_name": "wpi_5.png"                                  │
│    }                                                            │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│ 3. AI CONSUMER                                                  │
│    • Read ALL events (no filtering)                             │
│    • Calculate temp_delta                                       │
│    • Call Gemini for each image                                 │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│ 4. GEMINI AI (Visual Analysis)                                  │
│    • Download thermal image                                     │
│    • Analyze visual content                                     │
│    • Detect hotspots from image                                 │
│    • Return structured result                                   │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│ 5. KAFKA TOPIC: gridpulse.anomalies                            │
│    {                                                            │
│      "event_id": "abc-123",                                     │
│      "defect_type": "hotspot",                                  │
│      "risk_score": 85,                                          │
│      "is_hotspot": true,                                        │
│      "reasoning": "Bright thermal signature...",                │
│      "action": "Schedule inspection"                            │
│    }                                                            │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│ 6. DASHBOARD                                                    │
│    • Display on map                                             │
│    • Red pin if risk_score > 70                                 │
│    • Green pin if risk_score < 70                               │
│    • Show AI reasoning                                          │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🎯 Key Benefits

### 1. **Accuracy**
- ✅ AI analyzes actual image content
- ✅ Detects visual thermal patterns
- ✅ Not fooled by temperature alone
- ✅ Learns from real thermal signatures

### 2. **Flexibility**
- ✅ No hardcoded lists to maintain
- ✅ Works with any thermal images
- ✅ Adapts to different equipment types
- ✅ Handles edge cases

### 3. **Transparency**
- ✅ AI provides reasoning
- ✅ Risk scores are explainable
- ✅ Can audit AI decisions
- ✅ Improves over time

### 4. **Scalability**
- ✅ Works with 34 or 3,400 images
- ✅ No manual labeling required
- ✅ Consistent analysis
- ✅ Production-ready

---

## 📈 Expected Results

### Simulator Output:
```
Event 1  → wpi_1.png  → temp_delta: 28.3°C → Sent to AI
Event 2  → wpi_2.png  → temp_delta: 19.7°C → Sent to AI
Event 3  → wpi_3.png  → temp_delta: 31.2°C → Sent to AI
...
Event 34 → wpi_34.png → temp_delta: 22.5°C → Sent to AI

Total: 34 events, ALL sent to Gemini
```

### AI Analysis:
```
wpi_1.png  → Gemini: "Hotspot detected" → risk_score: 85 → Red pin
wpi_2.png  → Gemini: "Normal" → risk_score: 20 → Green pin
wpi_3.png  → Gemini: "Normal" → risk_score: 15 → Green pin
wpi_5.png  → Gemini: "Hotspot detected" → risk_score: 92 → Red pin
...
```

### Dashboard:
```
Total Events: 34
Hotspots Detected: ~8-15 (varies based on actual images)
Avg Risk Score: ~40-60
Map: Mix of red and green pins based on AI analysis
```

---

## 🔧 Configuration

### Simulator Config:
```yaml
# config/simulator_config.yaml
runtime_seconds: 34
event_rate: 1
# No hotspot_probability - not used!
```

### AI Consumer:
```python
# ai_integration/ai_consumer.py
# No filtering threshold
# All events processed
```

### Gemini Model:
```python
# ai_integration/gemini_detector_v2.py
model_name = 'gemini-2.5-flash'
# Multimodal: text + image analysis
```

---

## 🧪 Testing

### Test AI Detection:

```bash
# 1. Clean start
./start_fresh_demo.sh

# 2. Run simulator (34 events)
./run_simulator.sh

# 3. Run AI consumer (in another terminal)
./run_ai_consumer.sh

# 4. Watch output:
# - Simulator: 34 events sent
# - AI Consumer: 34 images analyzed
# - Dashboard: Mix of red/green pins based on AI
```

### Verify AI Decisions:

```bash
# Check anomalies topic
python tools/kafka_consumer_test.py

# Look for:
# - defect_type: "hotspot" or "normal"
# - risk_score: 0-100
# - reasoning: AI explanation
# - is_hotspot: true/false
```

---

## 🎓 Why This Approach?

### Problem with Hardcoded Lists:
```python
# ❌ BAD: Hardcoded hotspot list
hotspot_images = ["wpi_1.png", "wpi_2.png", ...]

# Issues:
# - Assumes we know which are hotspots
# - Doesn't look at actual image
# - Can't adapt to new images
# - Not production-ready
```

### Problem with Random Probability:
```python
# ❌ BAD: Random hotspot assignment
is_hotspot = random.random() < 0.15

# Issues:
# - No connection to image content
# - Same image gets different results
# - Not reproducible
# - Not accurate
```

### Solution: AI-Driven Detection:
```python
# ✅ GOOD: AI analyzes actual image
result = gemini.detect_hotspot(image_url, temp_data)

# Benefits:
# - Sees actual thermal patterns
# - Consistent and reproducible
# - Explainable (provides reasoning)
# - Production-ready
```

---

## 📊 Comparison

| Approach | Accuracy | Scalability | Flexibility | Production-Ready |
|----------|----------|-------------|-------------|------------------|
| Hardcoded List | ❌ Low | ❌ No | ❌ No | ❌ No |
| Random Probability | ❌ Very Low | ✅ Yes | ❌ No | ❌ No |
| **AI Detection** | ✅ **High** | ✅ **Yes** | ✅ **Yes** | ✅ **Yes** |

---

## 🎉 Summary

**Old Approach:**
- ❌ Hardcoded hotspot list (18 images)
- ❌ Assumed we knew which were hotspots
- ❌ Didn't analyze actual images

**New Approach:**
- ✅ All 34 images sent to Gemini AI
- ✅ AI analyzes actual thermal content
- ✅ Hotspots determined by visual analysis
- ✅ Accurate, scalable, production-ready!

**The AI is now in charge of hotspot detection!** 🤖🔥
