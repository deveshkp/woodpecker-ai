-- ============================================================
-- GridPulse AI - Simple Filtering Approach
-- Filter hotspots in Flink, process AI externally
-- ============================================================
-- Purpose: Use Flink to filter, Python consumer for AI
-- This is the PRACTICAL approach for Confluent Cloud
-- ============================================================

-- STEP 1: Create intermediate topic for hotspots only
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

-- STEP 2: Filter and write hotspots to intermediate topic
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

-- ============================================================
-- WORKFLOW:
-- 1. Flink filters hotspots → gridpulse.hotspots topic
-- 2. Python AI consumer reads gridpulse.hotspots
-- 3. Python calls Gemini API
-- 4. Python writes results → gridpulse.anomalies
--
-- BENEFITS:
-- - Works with Confluent Cloud Flink (no special features needed)
-- - Full control over AI calls and error handling
-- - Can implement retry logic, rate limiting, etc.
-- - Separates concerns: Flink for streaming, Python for AI
-- ============================================================
