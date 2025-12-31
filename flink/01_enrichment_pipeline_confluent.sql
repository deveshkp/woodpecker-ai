-- ============================================================
-- GridPulse AI - Flink Enrichment Pipeline
-- FOR CONFLUENT CLOUD FLINK (Simplified - No credentials needed)
-- ============================================================
-- Purpose: Read from gridpulse.frames, calculate temp_delta,
--          write to gridpulse.enriched
-- ============================================================

-- In Confluent Cloud Flink, Kafka topics are automatically
-- available as tables. You just need to create the enrichment query.

-- Step 1: Create enrichment statement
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

-- ============================================================
-- IMPORTANT NOTES FOR CONFLUENT CLOUD FLINK:
-- ============================================================
-- 1. Topics must already exist (we created them in Milestone 1):
--    - gridpulse.frames (input)
--    - gridpulse.enriched (output)
--
-- 2. Confluent Cloud Flink auto-discovers topics and creates
--    table mappings. You may need to:
--    a) Go to Confluent Cloud UI > Flink
--    b) Create a new Flink SQL statement
--    c) Paste the INSERT statement above
--
-- 3. Schema inference: Confluent Cloud Flink will infer the
--    schema from the JSON messages in the topics.
--
-- 4. If you need to explicitly define the schema, use:
--    CREATE TABLE gridpulse_frames (
--      event_id STRING,
--      drone_id STRING,
--      ts BIGINT,
--      lat DOUBLE,
--      lon DOUBLE,
--      ambient_temp DOUBLE,
--      max_temp DOUBLE,
--      image_url STRING
--    );
--
-- 5. The temp_delta calculation preserves all original fields
--    and adds the new calculated field.
--
-- 6. UUID (event_id) is preserved for lineage tracking.
-- ============================================================
