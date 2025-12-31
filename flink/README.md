# Flink Streaming Pipeline - Enrichment

This directory contains Flink SQL statements for the enrichment pipeline.

## Overview

The enrichment pipeline:
1. Reads events from `gridpulse.frames` topic
2. Calculates `temp_delta = max_temp - ambient_temp`
3. Writes enriched events to `gridpulse.enriched` topic
4. Preserves UUID (event_id) for lineage tracking

## Files

- `01_enrichment_pipeline_confluent.sql` - **Use this for Confluent Cloud Flink** (simplified)
- `01_enrichment_pipeline.sql` - Generic Flink SQL (for reference)

## Setup Instructions for Confluent Cloud Flink

### Step 1: Access Flink in Confluent Cloud

1. Log in to [Confluent Cloud](https://confluent.cloud)
2. Navigate to your environment
3. Click on **"Flink"** in the left sidebar
4. Click **"Create Flink Compute Pool"** (if not already created)
   - Choose region: `us-east1` (same as your Kafka cluster)
   - Select compute size: **Small** (sufficient for demo)

### Step 2: Create Flink SQL Statement

1. In Flink UI, click **"Open SQL Workspace"**
2. You'll see a SQL editor

### Step 3: Verify Topics are Visible

Confluent Cloud Flink automatically discovers your Kafka topics. To verify:

```sql
SHOW TABLES;
```

You should see:
- `gridpulse_frames`
- `gridpulse_enriched`
- `gridpulse_anomalies`

If topics are not visible, you may need to create table mappings (see Alternative Setup below).

### Step 4: Create the Enrichment Pipeline

Copy and paste this SQL statement:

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

**Note**: Use backticks around topic names with dots (e.g., `` `gridpulse.frames` ``)

### Step 5: Run the Statement

1. Click **"Run"** or **"Submit"**
2. The statement will start processing
3. Flink will continuously read from `gridpulse.frames` and write to `gridpulse.enriched`

### Step 6: Verify Enrichment is Working

Run this query to see enriched data:

```sql
SELECT 
  event_id,
  drone_id,
  ambient_temp,
  max_temp,
  temp_delta,
  CASE 
    WHEN temp_delta > 25 THEN 'HOTSPOT'
    ELSE 'NORMAL'
  END AS status
FROM `gridpulse.enriched`
LIMIT 10;
```

## Alternative Setup (If Topics Not Auto-Discovered)

If Confluent Cloud Flink doesn't auto-discover your topics, create table mappings explicitly:

### Create Input Table

```sql
CREATE TABLE gridpulse_frames (
  event_id STRING,
  drone_id STRING,
  ts BIGINT,
  lat DOUBLE,
  lon DOUBLE,
  ambient_temp DOUBLE,
  max_temp DOUBLE,
  image_url STRING
) WITH (
  'connector' = 'kafka',
  'topic' = 'gridpulse.frames',
  'value.format' = 'json'
);
```

### Create Output Table

```sql
CREATE TABLE gridpulse_enriched (
  event_id STRING,
  drone_id STRING,
  ts BIGINT,
  lat DOUBLE,
  lon DOUBLE,
  ambient_temp DOUBLE,
  max_temp DOUBLE,
  image_url STRING,
  temp_delta DOUBLE,
  PRIMARY KEY (event_id) NOT ENFORCED
) WITH (
  'connector' = 'kafka',
  'topic' = 'gridpulse.enriched',
  'value.format' = 'json'
);
```

### Then Run Enrichment

```sql
INSERT INTO gridpulse_enriched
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
FROM gridpulse_frames;
```

## Testing the Pipeline

### 1. Generate Test Data

From your local machine:

```bash
cd /Users/devpa/git-repo/woodpecker
source venv/bin/activate
python simulator/drone_simulator.py --runtime 10 --rate 5
```

### 2. Check Enriched Data in Confluent Cloud

In Flink SQL Workspace:

```sql
SELECT * FROM `gridpulse.enriched` LIMIT 10;
```

### 3. Verify temp_delta Calculation

```sql
SELECT 
  event_id,
  ambient_temp,
  max_temp,
  temp_delta,
  (max_temp - ambient_temp) AS calculated_delta,
  CASE 
    WHEN ABS(temp_delta - (max_temp - ambient_temp)) < 0.01 THEN 'CORRECT'
    ELSE 'ERROR'
  END AS validation
FROM `gridpulse.enriched`
LIMIT 10;
```

All rows should show `CORRECT` in the validation column.

### 4. Check for Hotspots

```sql
SELECT 
  event_id,
  drone_id,
  temp_delta,
  lat,
  lon
FROM `gridpulse.enriched`
WHERE temp_delta > 25
ORDER BY temp_delta DESC
LIMIT 10;
```

## Monitoring

### Check Pipeline Status

In Confluent Cloud Flink UI:
1. Go to **"Statements"** tab
2. Find your INSERT statement
3. Check status: Should be **"RUNNING"**
4. View metrics: Records processed, throughput, etc.

### Check Topic Messages

In Confluent Cloud:
1. Go to **"Topics"** > `gridpulse.enriched`
2. Click **"Messages"** tab
3. Verify enriched events are appearing
4. Check that `temp_delta` field is present

## Troubleshooting

### Issue: Topics not visible in Flink

**Solution**: 
- Ensure topics exist in the same environment/cluster
- Try creating explicit table mappings (see Alternative Setup)
- Check that Flink compute pool is in the same region

### Issue: Schema mismatch errors

**Solution**:
- Verify JSON format in `gridpulse.frames` topic
- Check field names match exactly (case-sensitive)
- Use `SHOW CREATE TABLE gridpulse_frames` to see inferred schema

### Issue: No data in enriched topic

**Solution**:
- Check that simulator is running and sending data
- Verify INSERT statement is RUNNING (not STOPPED)
- Check Flink logs for errors
- Ensure `gridpulse.enriched` topic exists

### Issue: temp_delta calculation incorrect

**Solution**:
- Verify data types (DOUBLE for temperatures)
- Check for NULL values: `WHERE ambient_temp IS NOT NULL AND max_temp IS NOT NULL`
- Add explicit CAST if needed: `CAST((max_temp - ambient_temp) AS DOUBLE)`

## Performance Tuning

For the demo (low volume), default settings are fine. For production:

```sql
-- Add parallelism hint
INSERT INTO gridpulse_enriched /*+ OPTIONS('sink.parallelism'='4') */
SELECT ...
```

## Next Steps

Once enrichment is working:
1. Verify enriched data in `gridpulse.enriched` topic
2. Proceed to **Milestone 4: AI Integration** (Vertex AI/Gemini calls)
3. Filter events with `temp_delta > 25` before calling AI

## Data Flow

```
Simulator → gridpulse.frames → Flink Enrichment → gridpulse.enriched → AI Detection
                                 (calculate temp_delta)
```

## Schema

### Input (gridpulse.frames)
```json
{
  "event_id": "uuid",
  "drone_id": "GRID-001",
  "ts": 1735689231000,
  "lat": 40.7580,
  "lon": -73.9855,
  "ambient_temp": 22.0,
  "max_temp": 48.5,
  "image_url": "https://storage.googleapis.com/..."
}
```

### Output (gridpulse.enriched)
```json
{
  "event_id": "uuid",
  "drone_id": "GRID-001",
  "ts": 1735689231000,
  "lat": 40.7580,
  "lon": -73.9855,
  "ambient_temp": 22.0,
  "max_temp": 48.5,
  "image_url": "https://storage.googleapis.com/...",
  "temp_delta": 26.5  // NEW FIELD
}
```

## Success Criteria

- ✅ Flink statement is RUNNING
- ✅ Events appear in `gridpulse.enriched` topic
- ✅ temp_delta field is correctly calculated
- ✅ UUID (event_id) is preserved
- ✅ All original fields are present
- ✅ Latency < 2 seconds (check in Flink metrics)
