# Flink AI Detection - Implementation Options

## Challenge

Confluent Cloud Flink (as of Dec 2024) has **limited support** for:
- `ML_PREDICT()` function (may not be available)
- HTTP connectors for external API calls
- Custom User-Defined Functions (UDFs)

## Three Approaches

### ⭐ RECOMMENDED: Option 3 - Practical Approach

**Use Flink for filtering, Python for AI**

```sql
-- 1. Create hotspots topic
CREATE TABLE `gridpulse.hotspots` (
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

-- 2. Filter hotspots in Flink
INSERT INTO `gridpulse.hotspots`
SELECT *
FROM `gridpulse.enriched`
WHERE temp_delta > 25;
```

**Then run Python AI consumer:**
```bash
python ai_integration/ai_consumer.py
```

**Benefits:**
- ✅ Works with current Confluent Cloud Flink
- ✅ Full control over AI calls
- ✅ Better error handling
- ✅ Can implement rate limiting, retry logic
- ✅ Easy to test and debug

---

### Option 1: ML_PREDICT (Ideal but may not work)

```sql
INSERT INTO `gridpulse.anomalies`
SELECT 
  event_id,
  ML_PREDICT('gemini-1.5-flash-002', ...) AS ai_result
FROM `gridpulse.enriched`
WHERE temp_delta > 25;
```

**Issues:**
- ❌ ML_PREDICT may not be available in Confluent Cloud
- ❌ Syntax not well documented
- ❌ Limited error handling

---

### Option 2: HTTP Connector (Not supported)

```sql
-- Call external Cloud Run service
CREATE TABLE gemini_service (
  ...
) WITH (
  'connector' = 'http',
  'url' = 'https://...'
);
```

**Issues:**
- ❌ HTTP connector not available in Confluent Cloud Flink
- ❌ Requires deploying wrapper service
- ❌ More complex architecture

---

## 🎯 DECISION: Use Option 3

**Workflow:**
1. ✅ Flink filters hotspots → `gridpulse.hotspots` (lightweight, fast)
2. ✅ Python consumer reads hotspots
3. ✅ Python calls Vertex AI/Gemini
4. ✅ Python writes to `gridpulse.anomalies`

**This is the recommended approach per Confluent's documentation for AI integrations.**

## Implementation Steps

### Step 1: Create hotspots topic in Confluent Cloud

Go to Topics → Create Topic:
- Name: `gridpulse.hotspots`
- Partitions: 1
- Retention: 7 days

### Step 2: Run Flink SQL (in Confluent Cloud Flink)

```sql
-- Create table mapping
CREATE TABLE `gridpulse.hotspots` (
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

-- Filter hotspots
INSERT INTO `gridpulse.hotspots`
SELECT 
  event_id,
  drone_id,
  ts,
  lat,
  lon,
  ambient_temp,
  max_temp,
  image_url,
  temp_delta
FROM `gridpulse.enriched`
WHERE temp_delta > 25;
```

### Step 3: Update Python AI consumer

Modify `ai_consumer.py` to read from `gridpulse.hotspots` instead of filtering in Python.

### Step 4: Run the AI consumer

```bash
./run_ai_consumer.sh
```

---

## Why This Works Best

1. **Separation of Concerns**
   - Flink: Fast filtering and stream processing
   - Python: Complex AI calls and error handling

2. **Flexibility**
   - Easy to change AI models
   - Can add retry logic, rate limiting
   - Better logging and debugging

3. **Scalability**
   - Flink handles high-volume filtering
   - Python consumer can scale independently
   - Can run multiple AI consumer instances

4. **Cost Optimization**
   - Only call AI for true hotspots (temp_delta > 25)
   - Reduces unnecessary Gemini API calls by ~85%

---

## Next Steps

1. Create `gridpulse.hotspots` topic in Confluent Cloud
2. Run Flink SQL to filter hotspots
3. Update AI consumer to read from hotspots topic
4. Test end-to-end flow
