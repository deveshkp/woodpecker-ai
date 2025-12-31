# 🎨 Enhanced Dashboard Features

## ✨ New Features Added

### 1. 🚁 **Animated Drone Movement**
- Drone icon (🚁) appears on the map
- Moves smoothly to each event location
- Floating animation for realistic effect
- Map follows the drone automatically

### 2. 📍 **Pin Drop Animation**
- Pins "drop" onto the map with animation
- **Green pins** 🟢 = Normal readings
- **Red pins** 🔴 = Hotspots detected
- Pins have a pointer/tail for better visibility

### 3. 🔖 **Event UUID Display & Actions**
- Every event card shows its UUID
- **📋 Copy Button**: Copy UUID to clipboard
- **🔍 Trace Button**: View event journey through topics

### 4. 🔍 **Event Trace Modal**
Shows complete event lineage:
- **Step 1**: Simulator generated → `gridpulse.frames`
- **Step 2**: Flink enriched → `gridpulse.enriched`
- **Step 3**: AI analyzed → `gridpulse.anomalies`
- **Step 4**: Dashboard displayed → WebSocket
- Includes Kafka consumer commands to trace manually

### 5. 📊 **Enhanced Event Cards**
- Click any event to focus on map
- UUID visible with copy/trace actions
- Better popup details on map markers
- Smooth slide-in animations

---

## 🎬 How to Use

### Start Everything

```bash
# Terminal 1: Dashboard
./run_dashboard.sh

# Terminal 2: Simulator (generates events)
./run_simulator.sh

# Terminal 3: AI Consumer (detects hotspots)
./run_ai_consumer.sh
```

### What You'll See

1. **Dashboard opens** in browser automatically
2. **Drone appears** on map (🚁) at starting position
3. **As events arrive**:
   - Drone moves to event location
   - Pin drops with animation (green or red)
   - Event card appears in feed
   - Statistics update

### Interact with Events

**Click Event Card**:
- Map focuses on that location
- Marker popup opens

**Copy UUID**:
- Click "📋 Copy" button
- UUID copied to clipboard
- Use for manual tracing

**Trace Event**:
- Click "🔍 Trace" button
- Modal opens showing:
  - Complete event journey
  - Data at each stage
  - Kafka topics involved
  - Commands to trace manually

---

## 🔍 Tracing Events in Kafka

### Using the Dashboard

1. Click any event in the feed
2. Click "🔍 Trace" button
3. See complete event lineage

### Using Command Line

```bash
# Trace a specific event UUID
python tools/trace_event.py <event_id>

# Example:
python tools/trace_event.py abc-123-def-456
```

This will search all topics and show where the event appears.

### Manual Kafka Search

```bash
# Search in frames topic
kafka-console-consumer --topic gridpulse.frames \
  --from-beginning | grep "your-event-id"

# Search in anomalies topic
kafka-console-consumer --topic gridpulse.anomalies \
  --from-beginning | grep "your-event-id"
```

---

## 🎨 Visual Flow

```
┌─────────────────────────────────────────────────────────┐
│                    DASHBOARD VIEW                        │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  🗺️  MAP                        📊 EVENT FEED           │
│  ┌──────────────────┐           ┌──────────────────┐   │
│  │                  │           │ 🔥 HOTSPOT       │   │
│  │    🚁 ← Drone    │           │ Risk: 88         │   │
│  │       moves      │           │ Temp: 36°C       │   │
│  │                  │           │ 🔖 abc-123...    │   │
│  │  🔴 ← Pin drops  │           │ [📋 Copy] [🔍]   │   │
│  │  🟢    here      │           └──────────────────┘   │
│  │  🟢              │           ┌──────────────────┐   │
│  └──────────────────┘           │ ✅ Normal        │   │
│                                 │ Risk: 15         │   │
│                                 └──────────────────┘   │
└─────────────────────────────────────────────────────────┘

When you click "🔍 Trace":

┌─────────────────────────────────────────────────────────┐
│                   🔍 EVENT TRACE                         │
├─────────────────────────────────────────────────────────┤
│  Event UUID: abc-123-def-456-789                        │
│                                                          │
│  Event Journey Through Topics:                          │
│  ●─ 1️⃣ Simulator Generated                              │
│  │   Topic: gridpulse.frames                            │
│  │   { event_id, lat, lon, temp... }                    │
│  │                                                       │
│  ●─ 2️⃣ Flink Enriched                                   │
│  │   Topic: gridpulse.enriched                          │
│  │   Added: temp_delta = 36.5°C                         │
│  │                                                       │
│  ●─ 3️⃣ AI Analyzed                                      │
│  │   Topic: gridpulse.anomalies                         │
│  │   { defect_type, risk_score, explanation... }        │
│  │                                                       │
│  ●─ 4️⃣ Dashboard Displayed                              │
│      WebSocket: ws://localhost:8000/ws/stream           │
│      Displayed on map at (40.758, -73.985)              │
│                                                          │
│  Kafka Consumer Commands:                               │
│  kafka-console-consumer --topic gridpulse.frames \      │
│    --from-beginning | grep "abc-123-def-456"            │
│                                                          │
│                              [Close]                     │
└─────────────────────────────────────────────────────────┘
```

---

## 🎯 Demo Flow

### Perfect Demo Sequence

1. **Start dashboard** → Browser opens, drone appears
2. **Start simulator** → Events begin flowing
3. **Start AI consumer** → Hotspots detected
4. **Watch the magic**:
   - Drone moves across map 🚁
   - Pins drop at each location 📍
   - Event cards slide in 📊
   - Click event → Map focuses
   - Click "Trace" → See full journey

### Show the Audience

**"Watch the drone move in real-time"**
- Point to the 🚁 icon moving on map
- Show how it follows the power line path

**"See pins drop for each event"**
- Green = normal reading
- Red = hotspot detected

**"Click any event to trace its journey"**
- Click "🔍 Trace" button
- Show the 4-step journey
- Explain each Kafka topic

**"Copy UUID to trace manually"**
- Click "📋 Copy"
- Show command line trace tool
- Demonstrate searching Kafka topics

---

## 🐛 Troubleshooting

### Drone not moving

- Check simulator is running: `ps aux | grep simulator`
- Check events are flowing: `python tools/kafka_consumer_test.py`
- Refresh browser

### Pins not appearing

- Check AI consumer is running: `ps aux | grep ai_consumer`
- Check WebSocket connection (green dot in header)
- Check browser console (F12) for errors

### Trace modal not showing

- Make sure you're clicking "🔍 Trace" not "📋 Copy"
- Check browser console for JavaScript errors
- Refresh page

### UUID copy not working

- Some browsers require HTTPS for clipboard API
- Use the prompt fallback that appears
- Or manually copy from trace modal

---

## 📊 Performance

- **Drone animation**: 20 frames, smooth 60fps
- **Pin drop**: 0.6 second animation
- **Trace modal**: <100ms to open
- **UUID copy**: Instant

---

## 🎓 Technical Details

### Drone Movement
- Uses Leaflet marker animation
- 20 interpolation steps
- RequestAnimationFrame for smoothness
- Follows power line coordinates from simulator

### Pin Drop Animation
- CSS keyframe animation
- Drops from -50px with bounce
- 0.6s duration with ease-out
- Delayed 800ms after drone arrives

### Event Tracing
- Tracks event_id through all topics
- Shows data transformation at each stage
- Provides Kafka commands for manual verification
- Modal with timeline visualization

---

## 🚀 Next Enhancements (Future)

- [ ] Drone trail showing path history
- [ ] Cluster pins when zoomed out
- [ ] Real-time event filtering
- [ ] Export trace data as JSON
- [ ] Multiple drone support
- [ ] 3D map view

---

**Enjoy your enhanced dashboard!** 🎉

**Questions?** Check the main README or DEMO_GUIDE.md
