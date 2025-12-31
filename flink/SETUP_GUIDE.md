# Confluent Cloud Flink - Quick Setup Guide

## Step-by-Step Instructions

### 1. Access Confluent Cloud Flink

1. Go to https://confluent.cloud
2. Log in to your account
3. Select your environment (where your Kafka cluster is)
4. Click **"Flink"** in the left sidebar

### 2. Create Flink Compute Pool (if needed)

If you don't have a Flink compute pool yet:

1. Click **"Create Compute Pool"**
2. Configure:
   - **Name**: `gridpulse-flink-pool`
   - **Region**: `us-east1` (same as your Kafka cluster)
   - **Max CFUs**: 5 (sufficient for demo)
3. Click **"Continue"** and **"Launch"**
4. Wait for pool to be provisioned (~2-3 minutes)

### 3. Open SQL Workspace

1. Once compute pool is ready, click **"Open SQL Workspace"**
2. You'll see a SQL editor interface

### 4. Check Available Topics

Run this to see your topics:

```sql
SHOW TABLES;
```

Expected output:
- `gridpulse.frames`
- `gridpulse.enriched`
- `gridpulse.anomalies`

### 5. Create Enrichment Statement

#### Option A: If topics are auto-discovered (preferred)

Copy and paste this:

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

#### Option B: If you need to create table mappings first

**Step 1**: Create input table mapping:

```sql
CREATE TABLE `gridpulse.frames` (
  event_id STRING,
  drone_id STRING,
  ts BIGINT,
  lat DOUBLE,
  lon DOUBLE,
  ambient_temp DOUBLE,
  max_temp DOUBLE,
  image_url STRING
);
```

**Step 2**: Create output table mapping:

```sql
CREATE TABLE `gridpulse.enriched` (
  event_id STRING,
  drone_id STRING,
  ts BIGINT,
  lat DOUBLE,
  lon DOUBLE,
  ambient_temp DOUBLE,
  max_temp DOUBLE,
  image_url STRING,
  temp_delta DOUBLE
);
```

**Step 3**: Create enrichment statement (same as Option A above)

### 6. Run the Statement

1. Click **"Run"** or **"Submit"** button
2. Statement will start processing
3. Status should show **"RUNNING"**

### 7. Verify It's Working

Run this query to see enriched data:

```sql
SELECT 
  event_id,
  drone_id,
  ambient_temp,
  max_temp,
  temp_delta,
  CASE 
    WHEN temp_delta > 25 THEN '🔥 HOTSPOT'
    ELSE '✅ NORMAL'
  END AS status
FROM `gridpulse.enriched`
LIMIT 10;
```

### 8. Generate Test Data

From your local terminal:

```bash
cd /Users/devpa/git-repo/woodpecker
source venv/bin/activate
./run_simulator.sh quick
```

### 9. Check Results

Go back to Flink SQL Workspace and run:

```sql
SELECT COUNT(*) as total_events FROM `gridpulse.enriched`;
```

You should see the count increasing as simulator sends events.

## Visual Verification

### In Confluent Cloud UI

1. Go to **Topics** > `gridpulse.enriched`
2. Click **Messages** tab
3. You should see messages with `temp_delta` field

### Example Enriched Message

```json
{
  "event_id": "a078e24b-d4aa-442f-9436-afc6d846ab69",
  "drone_id": "GRID-001",
  "ts": 1735689231000,
  "lat": 40.758893,
  "lon": -73.984659,
  "ambient_temp": 27.1,
  "max_temp": 56.9,
  "image_url": "https://storage.googleapis.com/wp-ai-bucket/photos/thermal_images/wpi_8.png?...",
  "temp_delta": 29.8
}
```

## Troubleshooting

### "Table not found" error

Try using backticks around table names:
```sql
SELECT * FROM `gridpulse.frames` LIMIT 1;
```

### No data appearing

1. Check simulator is running: `./run_simulator.sh test`
2. Verify data in input topic: Go to Topics > `gridpulse.frames` > Messages
3. Check Flink statement status: Should be "RUNNING"
4. Look at Flink logs for errors

### Schema errors

If you get schema mismatch errors, explicitly create tables with correct schema (see Option B above).

## Success Checklist

- [ ] Flink compute pool created and running
- [ ] SQL workspace accessible
- [ ] Topics visible in Flink
- [ ] INSERT statement created and RUNNING
- [ ] Enriched data appearing in `gridpulse.enriched` topic
- [ ] temp_delta correctly calculated
- [ ] UUID preserved in enriched events
- [ ] Latency < 2 seconds

## Next: Test the Pipeline

Once everything is working, proceed to test script:

```bash
cd /Users/devpa/git-repo/woodpecker
source venv/bin/activate
python tools/test_enrichment.py
```

(We'll create this test script next)
