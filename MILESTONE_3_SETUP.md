# Milestone 3: Flink Enrichment Pipeline - Setup Instructions

## Overview

This milestone sets up the Flink enrichment pipeline that:
- Reads from `gridpulse.frames` topic
- Calculates `temp_delta = max_temp - ambient_temp`
- Writes to `gridpulse.enriched` topic
- Preserves UUID for lineage tracking

## Quick Setup (5 minutes)

### 1. Access Confluent Cloud Flink

Go to: https://confluent.cloud → Your Environment → **Flink**

### 2. Create Compute Pool (if needed)

- Name: `gridpulse-flink-pool`
- Region: `us-east1`
- Max CFUs: 5

### 3. Open SQL Workspace

Click **"Open SQL Workspace"**

### 4. Run This SQL Statement

```sql
INSERT INTO `gridpulse.enriched`
SELECT 
  event_id,
  drone_id,
  ts,
  lat,
  lon,
  ambient_temp,
  max_temp,
  image_url,
  CAST((max_temp - ambient_temp) AS DOUBLE) AS temp_delta
FROM `gridpulse.frames`;
```

Click **"Run"** → Statement should show **"RUNNING"**

### 5. Test It

From your terminal:

```bash
cd /Users/devpa/git-repo/woodpecker
source venv/bin/activate

# Send test data
./run_simulator.sh quick

# Test enrichment (in another terminal)
python tools/test_enrichment.py
```

## Detailed Documentation

See these files for more details:
- `flink/SETUP_GUIDE.md` - Step-by-step setup instructions
- `flink/README.md` - Complete documentation with troubleshooting
- `flink/01_enrichment_pipeline_confluent.sql` - SQL statement

## Verification

### Check in Confluent Cloud UI

1. Go to **Topics** → `gridpulse.enriched`
2. Click **Messages** tab
3. Verify messages have `temp_delta` field

### Check with Test Script

```bash
python tools/test_enrichment.py
```

Expected output:
```
✅ NORMAL Event 1:
   Event ID: e6036e19...
   Ambient: 21.9°C, Max: 27.8°C
   temp_delta: 5.9°C (expected: 5.9°C) ✅

🔥 HOTSPOT Event 2:
   Event ID: a078e24b...
   Ambient: 27.1°C, Max: 56.9°C
   temp_delta: 29.8°C (expected: 29.8°C) ✅
```

## Success Criteria

- [ ] Flink compute pool created and running
- [ ] SQL statement created and status is "RUNNING"
- [ ] Enriched events appearing in `gridpulse.enriched` topic
- [ ] temp_delta correctly calculated (verified with test script)
- [ ] UUID preserved in enriched events
- [ ] Latency < 2 seconds

## Troubleshooting

### Issue: Topics not visible

**Solution**: Create table mappings explicitly (see `flink/README.md` - Alternative Setup)

### Issue: No enriched data

**Solution**: 
1. Check Flink statement status (should be RUNNING)
2. Verify simulator is sending data: `./run_simulator.sh test`
3. Check input topic has data: Topics → `gridpulse.frames` → Messages

### Issue: Schema errors

**Solution**: Create explicit table definitions (see `flink/01_enrichment_pipeline.sql`)

## Next Steps

Once enrichment is working:
1. Mark Milestone 3 as complete
2. Proceed to **Milestone 4: AI Integration** (Vertex AI/Gemini)

## Files Created

```
flink/
├── 01_enrichment_pipeline.sql           # Generic Flink SQL
├── 01_enrichment_pipeline_confluent.sql # Confluent Cloud version
├── README.md                            # Full documentation
└── SETUP_GUIDE.md                       # Quick setup guide

tools/
└── test_enrichment.py                   # Test script
```

## Data Flow

```
Simulator → gridpulse.frames → [Flink Enrichment] → gridpulse.enriched
                                 (add temp_delta)
```

## Schema Transformation

**Input** (`gridpulse.frames`):
```json
{
  "event_id": "uuid",
  "drone_id": "GRID-001",
  "ts": 1735689231000,
  "lat": 40.7580,
  "lon": -73.9855,
  "ambient_temp": 22.0,
  "max_temp": 48.5,
  "image_url": "https://..."
}
```

**Output** (`gridpulse.enriched`):
```json
{
  "event_id": "uuid",
  "drone_id": "GRID-001",
  "ts": 1735689231000,
  "lat": 40.7580,
  "lon": -73.9855,
  "ambient_temp": 22.0,
  "max_temp": 48.5,
  "image_url": "https://...",
  "temp_delta": 26.5  ← NEW FIELD
}
```

---

**Status**: Ready to set up in Confluent Cloud Flink
