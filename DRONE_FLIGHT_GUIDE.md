# 🚁 Drone Flight Visualization Guide

## ✨ What's New

Your dashboard now shows a **fully animated drone** that flies across the map in real-time!

### Key Features:

1. **🚁 Large, Visible Drone Icon**
   - 48px drone emoji (impossible to miss!)
   - Glowing blue shadow effect
   - Floating animation (up/down + rotation)
   - Always on top layer

2. **✈️ Flight Path Trail**
   - Blue dashed line showing drone's path
   - Shows last 20 positions
   - Creates a visual "breadcrumb" trail
   - Smooth curves between waypoints

3. **🎯 Smooth Movement**
   - 30-frame animation with ease-in-out
   - Realistic flight dynamics
   - Map follows drone automatically
   - Popup updates with current status

4. **📍 Pin Drops**
   - Pins drop at each scanned location
   - 🟢 Green = Normal reading
   - 🔴 Red = Hotspot detected
   - Animated drop with bounce effect

---

## 🎬 How to See It

### Step 1: Open Dashboard

**Refresh your browser** if already open, or open:
```
file:///Users/devpa/git-repo/woodpecker/dashboard/frontend/index.html
```

You should see:
- Map of NYC area
- Large 🚁 drone icon at starting position
- Drone popup: "Ready to scan power lines..."

### Step 2: Start Simulator

```bash
./run_simulator.sh
```

**What happens:**
- Simulator generates events at 10/second
- Each event has GPS coordinates along power lines
- Backend streams ALL events to dashboard
- Drone moves to each location in real-time

### Step 3: Watch the Drone Fly! 🚁

You'll see:
1. **Drone moves** smoothly from point to point
2. **Blue trail** appears behind drone
3. **Map follows** the drone automatically
4. **Statistics update** (Total Events counter)

### Step 4 (Optional): Add AI Detection

```bash
./run_ai_consumer.sh
```

**What this adds:**
- AI analyzes thermal images
- Red pins drop for hotspots
- Event cards appear in feed
- Hotspot statistics update

---

## 🎨 Visual Guide

### What You'll See on the Map:

```
┌─────────────────────────────────────────────────────────┐
│  NYC Power Grid Map                                     │
│                                                          │
│                    ╱╲                                   │
│                   ╱  ╲  ← Blue dashed trail            │
│                  ╱    ╲                                 │
│                 ╱      ╲                                │
│                ╱        🚁 ← Large drone (48px)        │
│               ╱           ╲                             │
│              🔴             ╲  ← Pins drop here        │
│             🟢               ╲                          │
│            🟢                 🟢                        │
│           🟢                                            │
│                                                          │
│  [Drone follows power line path in real-time]          │
└─────────────────────────────────────────────────────────┘
```

### Drone Popup (Updates Live):

```
┌──────────────────────────────┐
│ 🚁 Drone GRID-001            │
│ ✅ Normal scan               │
│ Temp Delta: 15.3°C           │
│ Location: 40.7580, -73.9855  │
└──────────────────────────────┘
```

Or when detecting hotspot:

```
┌──────────────────────────────┐
│ 🚁 Drone GRID-001            │
│ 🔥 Scanning hotspot          │
│ Temp Delta: 38.5°C           │
│ Location: 40.7612, -73.9832  │
└──────────────────────────────┘
```

---

## 🔧 Technical Details

### Backend Changes

**Now streams from `gridpulse.frames`:**
- Receives ALL events (not just anomalies)
- Sends `drone_move` events to frontend
- Also streams `anomaly` events for AI results
- Dual-consumer setup for complete visibility

**Message Types:**

1. **drone_move** - Every frame event
   ```json
   {
     "type": "drone_move",
     "data": {
       "event_id": "...",
       "lat": 40.7580,
       "lon": -73.9855,
       "temp_delta": 15.3,
       ...
     }
   }
   ```

2. **anomaly** - AI detection results
   ```json
   {
     "type": "anomaly",
     "data": {
       "event_id": "...",
       "defect_type": "hotspot",
       "risk_score": 88,
       ...
     }
   }
   ```

### Frontend Changes

**Drone Movement:**
- 30-step animation with ease-in-out
- RequestAnimationFrame for 60fps
- Smooth interpolation between points
- Map pans to follow drone

**Flight Trail:**
- Leaflet polyline with last 20 positions
- Blue color (#667eea) with 60% opacity
- Dashed line (5px dash, 10px gap)
- Auto-updates as drone moves

**Drone Icon:**
- 48x48px size (was 32x32)
- CSS animation (float + rotate)
- Drop shadow and glow effects
- Z-index 2000 (always on top)

---

## 📊 Performance

- **Animation FPS**: 60fps (smooth)
- **Movement Steps**: 30 frames per move
- **Trail Length**: 20 positions
- **Update Latency**: <100ms
- **Map Follow**: Smooth pan (0.5s)

---

## 🎯 Demo Flow

### Perfect Demo Sequence:

1. **Show empty dashboard**
   - "Here's our monitoring dashboard"
   - Point to the drone icon

2. **Start simulator**
   - "Now I'm starting the drone simulator"
   - "Watch the drone fly along the power lines"

3. **Point out features as they happen**
   - "See the drone moving in real-time"
   - "Notice the blue trail showing its path"
   - "The map follows the drone automatically"
   - "Statistics update with each scan"

4. **Start AI consumer**
   - "Now let's add AI detection"
   - "Red pins appear for hotspots"
   - "Green pins for normal readings"

5. **Click an event**
   - "Click any event to see details"
   - "Click 'Trace' to see its journey through Kafka"

---

## 🐛 Troubleshooting

### Drone Not Visible

**Check:**
1. Browser is refreshed (hard refresh: Cmd+Shift+R)
2. Dashboard backend is running: `curl http://localhost:8000/`
3. WebSocket connected (green dot in header)

**Fix:**
```bash
# Restart dashboard
pkill -f uvicorn
./run_dashboard.sh
```

### Drone Not Moving

**Check:**
1. Simulator is running: `ps aux | grep simulator`
2. Events flowing: `python tools/kafka_consumer_test.py`
3. Browser console for errors (F12)

**Fix:**
```bash
# Restart simulator
./run_simulator.sh
```

### No Trail Appearing

**Check:**
1. Zoom level (trail more visible when zoomed in)
2. Multiple events sent (trail needs 2+ points)

**Fix:**
- Zoom in on map (scroll wheel)
- Wait for more events

### Map Not Following Drone

**Check:**
1. Auto-pan is enabled (default)
2. You haven't manually panned away

**Fix:**
- Click drone icon to re-center
- Refresh page

---

## 🎓 How It Works

### Data Flow:

```
Simulator → Kafka (frames) → Backend → WebSocket → Frontend
   ↓                                                    ↓
Generates                                         Drone moves
GPS coords                                        Trail updates
every 0.1s                                        Pins drop
```

### Movement Algorithm:

```javascript
1. Receive event with (lat, lon)
2. Calculate path from current position
3. Animate over 30 steps with ease-in-out
4. Update trail polyline
5. Pan map to follow
6. Update drone popup
```

### Trail Management:

```javascript
1. Add new position to trail array
2. Keep only last 20 positions
3. Update polyline with new coordinates
4. Leaflet handles smoothing
```

---

## 🚀 Advanced Features

### Custom Drone Speed

Edit `dashboard/frontend/index.html`:

```javascript
// Change animation steps (lower = faster)
const steps = 30;  // Try 20 for faster, 40 for slower
```

### Custom Trail Length

```javascript
// Change trail points
if (this.trailPoints.length > 20) {  // Try 10 or 30
    this.trailPoints.shift();
}
```

### Custom Trail Color

```javascript
this.droneTrail = L.polyline([], {
    color: '#667eea',  // Change to any color
    weight: 3,         // Line thickness
    opacity: 0.6,      // Transparency
});
```

---

## 📖 Related Documentation

- `DASHBOARD_FEATURES.md` - All dashboard features
- `DEMO_GUIDE.md` - Complete demo walkthrough
- `README.md` - Project overview

---

## 🎉 Summary

You now have:
- ✅ Fully animated drone flying across map
- ✅ Blue flight trail showing path
- ✅ Smooth, realistic movement
- ✅ Real-time updates with every event
- ✅ Map following drone automatically
- ✅ Pin drops at each location
- ✅ Event tracing with UUID

**The drone is now impossible to miss!** 🚁

---

**Ready to fly? Refresh your browser and start the simulator!** 🚀
