# 🧹 Fresh Demo Setup Guide

## Problem Solved

You wanted a **clean slate for every demo** - no old data, starting from 0/0/0 every time!

## ✨ Solution

Two new scripts that:
1. Delete all old Kafka topics
2. Recreate topics with **5-second retention**
3. Wait for old data to expire
4. Restart dashboard with fresh stats
5. Start from 0/0/0 every time!

---

## 🚀 Quick Start

### Option 1: One-Command Fresh Demo

```bash
./start_fresh_demo.sh
```

This does everything:
- Cleans up old data
- Recreates topics with 5-second retention
- Waits for cleanup
- Restarts dashboard
- Ready for fresh demo!

### Option 2: Manual Cleanup

```bash
# Just cleanup (keep dashboard running)
./cleanup_demo.sh

# Then refresh browser and start simulator
```

---

## 📋 What Happens

### Step 1: Delete Old Topics
```
🗑️  Deleting:
   • gridpulse.frames
   • gridpulse.enriched
   • gridpulse.anomalies
```

### Step 2: Create Fresh Topics
```
✨ Creating with 5-second retention:
   • gridpulse.frames (retention: 5s)
   • gridpulse.enriched (retention: 5s)
   • gridpulse.anomalies (retention: 5s)
```

### Step 3: Wait for Cleanup
```
⏳ Waiting 10 seconds...
   (Old data expires after 5 seconds)
```

### Step 4: Restart Dashboard
```
🔄 Restarting dashboard...
   • Clears statistics
   • Resets to 0/0/0
   • Fresh WebSocket connections
```

---

## 🎬 Demo Workflow

### Before Each Demo:

```bash
# 1. Run cleanup
./start_fresh_demo.sh

# 2. Refresh browser
# Press Cmd+Shift+R (hard refresh)

# 3. Verify 0/0/0
# Dashboard should show:
#   Total Events: 0
#   Hotspots: 0
#   Avg Risk: 0
```

### Start Demo:

```bash
# Terminal 2: Start simulator
./run_simulator.sh

# Terminal 3: Start AI consumer
./run_ai_consumer.sh

# Watch dashboard:
# - Drone starts moving
# - Events count up from 0
# - Pins drop in real-time
# - Fresh data only!
```

---

## ⏱️ Data Retention

### How It Works:

**5-Second Retention:**
- Data expires 5 seconds after being written
- Kafka automatically deletes old messages
- Topics stay clean automatically

**Why 5 Seconds?**
- Fast enough to clear between demos
- Long enough for AI processing
- Prevents old data accumulation

**Example Timeline:**
```
T+0s:  Event written to Kafka
T+1s:  Event processed by AI
T+2s:  Event displayed on dashboard
T+5s:  Event expires and is deleted
T+10s: Topic is completely clean
```

---

## 🔧 Technical Details

### Topics Configuration:

```python
{
    'retention.ms': '5000',      # 5 seconds
    'cleanup.policy': 'delete',  # Delete old data
    'partitions': 1,
    'replication': 3
}
```

### Cleanup Process:

1. **Delete Topics** - Kafka Admin API
2. **Wait 5s** - Ensure deletion completes
3. **Create Topics** - With 5-second retention
4. **Wait 10s** - Old data expires
5. **Restart Dashboard** - Clear stats

### Dashboard Reset:

- Kills old backend process
- Starts fresh backend
- WebSocket reconnects
- Statistics reset to 0
- Event feed clears

---

## 📊 Before vs After

### Before Cleanup:
```
Dashboard:
  Total Events: 1,247
  Hotspots: 89
  Avg Risk: 67

Topics:
  gridpulse.frames: 1,247 messages
  gridpulse.anomalies: 89 messages
```

### After Cleanup:
```
Dashboard:
  Total Events: 0
  Hotspots: 0
  Avg Risk: 0

Topics:
  gridpulse.frames: 0 messages
  gridpulse.anomalies: 0 messages
```

---

## 🎯 Use Cases

### 1. Multiple Demos Per Day
```bash
# Demo 1
./start_fresh_demo.sh
./run_simulator.sh
# ... show demo ...

# Demo 2 (fresh start)
./start_fresh_demo.sh
./run_simulator.sh
# ... show demo ...
```

### 2. Testing Changes
```bash
# Test with fresh data
./start_fresh_demo.sh
./run_simulator.sh --runtime 10
# ... verify behavior ...

# Test again
./start_fresh_demo.sh
./run_simulator.sh --runtime 10
```

### 3. Development Workflow
```bash
# Make code changes
# ...

# Test with clean slate
./start_fresh_demo.sh
./run_simulator.sh
./run_ai_consumer.sh
```

---

## 🐛 Troubleshooting

### Dashboard Still Shows Old Data

**Problem:** Browser cached old stats

**Solution:**
```bash
# Hard refresh browser
Cmd+Shift+R (Mac)
Ctrl+Shift+R (Windows/Linux)
```

### Topics Not Empty

**Problem:** Data hasn't expired yet

**Solution:**
```bash
# Wait longer
sleep 10

# Or run cleanup again
./cleanup_demo.sh
```

### Dashboard Won't Start

**Problem:** Port 8000 in use

**Solution:**
```bash
# Kill old process
pkill -f uvicorn

# Run cleanup again
./cleanup_demo.sh
```

### Kafka Errors

**Problem:** Topics being recreated

**Solution:**
```bash
# Wait a moment and try again
sleep 5
./cleanup_demo.sh
```

---

## 📁 Files

### Scripts:
- `cleanup_demo.py` - Python cleanup script (main logic)
- `cleanup_demo.sh` - Shell wrapper for cleanup
- `start_fresh_demo.sh` - One-command fresh demo

### What They Do:
```
cleanup_demo.py:
  ├── Delete old topics
  ├── Create fresh topics (5s retention)
  ├── Wait for cleanup
  └── Restart dashboard

cleanup_demo.sh:
  └── Wrapper that calls cleanup_demo.py

start_fresh_demo.sh:
  ├── Calls cleanup_demo.sh
  └── Shows next steps
```

---

## ⚙️ Configuration

### Change Retention Time:

Edit `cleanup_demo.py`:

```python
config={
    'retention.ms': '5000',  # Change to 10000 for 10 seconds
    'cleanup.policy': 'delete',
}
```

### Skip Dashboard Restart:

Edit `cleanup_demo.py`:

```python
# Comment out this line:
# restart_dashboard()
```

---

## 💡 Best Practices

### 1. Always Cleanup Before Demo
```bash
# Make it a habit
./start_fresh_demo.sh
```

### 2. Verify 0/0/0
```bash
# Check dashboard shows zeros
# Before starting simulator
```

### 3. Wait for Cleanup
```bash
# Don't rush - let script finish
# Wait for "CLEANUP COMPLETE"
```

### 4. Hard Refresh Browser
```bash
# Clear browser cache
Cmd+Shift+R
```

---

## 🎓 How It Works

### Kafka Retention:

```
Message Lifecycle:
┌─────────────────────────────────────┐
│ T+0s: Message written               │
│ T+1s: Message consumed              │
│ T+2s: Message processed             │
│ T+5s: Message expires (retention)   │
│ T+10s: Message deleted by Kafka     │
└─────────────────────────────────────┘
```

### Dashboard Stats:

```
Stats Lifecycle:
┌─────────────────────────────────────┐
│ 1. Backend consumes from Kafka      │
│ 2. Stats increment in memory        │
│ 3. Dashboard restart → stats reset  │
│ 4. Fresh WebSocket → fresh data     │
└─────────────────────────────────────┘
```

---

## 🚀 Advanced Usage

### Cleanup Without Restart:

```python
# Edit cleanup_demo.py
# Comment out:
# restart_dashboard()
```

### Change Wait Time:

```python
# Edit cleanup_demo.py
def wait_for_cleanup():
    for i in range(20, 0, -1):  # Change 10 to 20
        print(f"   ⏱️  {i} seconds remaining...")
        time.sleep(1)
```

### Custom Retention:

```python
# Edit cleanup_demo.py
config={
    'retention.ms': '10000',  # 10 seconds
    'cleanup.policy': 'delete',
}
```

---

## 📖 Related Documentation

- `README.md` - Main project documentation
- `DEMO_GUIDE.md` - Complete demo walkthrough
- `DASHBOARD_FEATURES.md` - Dashboard features

---

## 🎉 Summary

You now have:
- ✅ One-command fresh demo setup
- ✅ 5-second data retention
- ✅ Automatic cleanup between demos
- ✅ Dashboard resets to 0/0/0
- ✅ No old data accumulation

**Every demo starts fresh!** 🧹✨

---

## 🎬 Quick Reference

```bash
# Fresh demo (recommended)
./start_fresh_demo.sh

# Just cleanup
./cleanup_demo.sh

# Verify cleanup
curl http://localhost:8000/api/stats
# Should show: {"total_events": 0, "hotspots_detected": 0, ...}

# Start demo
./run_simulator.sh
./run_ai_consumer.sh
```

**Run `./start_fresh_demo.sh` before every demo!** 🚀
