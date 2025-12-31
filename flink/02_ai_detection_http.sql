-- ============================================================
-- GridPulse AI - Flink AI Detection (HTTP Connector Approach)
-- Alternative if ML_PREDICT is not available
-- ============================================================
-- Purpose: Filter hotspots, call external AI service, write anomalies
-- ============================================================

-- STEP 1: Create table for AI service (Cloud Run or Cloud Function)
CREATE TABLE gemini_ai_service (
  event_id STRING,
  drone_id STRING,
  ts BIGINT,
  lat DOUBLE,
  lon DOUBLE,
  temp_delta DOUBLE,
  ambient_temp DOUBLE,
  max_temp DOUBLE,
  image_url STRING,
  
  -- Response fields
  defect_type STRING,
  risk_score INT,
  explanation STRING,
  action STRING
) WITH (
  'connector' = 'http',
  'url' = 'https://YOUR_CLOUD_RUN_URL/detect',
  'method' = 'POST',
  'format' = 'json'
);

-- STEP 2: Filter and enrich hotspots
CREATE VIEW hotspot_candidates AS
SELECT 
  event_id,
  drone_id,
  ts,
  lat,
  lon,
  temp_delta,
  ambient_temp,
  max_temp,
  image_url
FROM `gridpulse.enriched`
WHERE temp_delta > 25;

-- STEP 3: Call AI service (if HTTP connector supported)
-- This would require deploying a Cloud Run service that wraps Gemini

-- ============================================================
-- LIMITATION: Confluent Cloud Flink may not support:
-- 1. ML_PREDICT function
-- 2. HTTP connector for external API calls
-- 3. Custom UDFs
--
-- RECOMMENDED APPROACH: Use Python consumer (ai_consumer.py)
-- This gives us full control over AI calls and error handling
-- ============================================================
