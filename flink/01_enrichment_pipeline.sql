-- ============================================================
-- GridPulse AI - Flink Enrichment Pipeline
-- ============================================================
-- Purpose: Read from gridpulse.frames, calculate temp_delta,
--          write to gridpulse.enriched
-- ============================================================

-- Step 1: Create table for input topic (gridpulse.frames)
CREATE TABLE gridpulse_frames (
  event_id STRING,
  drone_id STRING,
  ts BIGINT,
  lat DOUBLE,
  lon DOUBLE,
  ambient_temp DOUBLE,
  max_temp DOUBLE,
  image_url STRING,
  event_time AS TO_TIMESTAMP_LTZ(ts, 3),
  WATERMARK FOR event_time AS event_time - INTERVAL '5' SECOND
) WITH (
  'connector' = 'kafka',
  'topic' = 'gridpulse.frames',
  'scan.startup.mode' = 'earliest-offset',
  'properties.bootstrap.servers' = 'pkc-619z3.us-east1.gcp.confluent.cloud:9092',
  'properties.security.protocol' = 'SASL_SSL',
  'properties.sasl.mechanism' = 'PLAIN',
  'properties.sasl.jaas.config' = 'org.apache.kafka.common.security.plain.PlainLoginModule required username="4EGTE4BCRVIA6V3L" password="cfltMIYmssBRiU083Z5KLtZaM9juh149j2M8C1oQSg0Bp6COuahnNgC25Jpq4q0g";',
  'value.format' = 'json'
);

-- Step 2: Create table for output topic (gridpulse.enriched)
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
  'properties.bootstrap.servers' = 'pkc-619z3.us-east1.gcp.confluent.cloud:9092',
  'properties.security.protocol' = 'SASL_SSL',
  'properties.sasl.mechanism' = 'PLAIN',
  'properties.sasl.jaas.config' = 'org.apache.kafka.common.security.plain.PlainLoginModule required username="4EGTE4BCRVIA6V3L" password="cfltMIYmssBRiU083Z5KLtZaM9juh149j2M8C1oQSg0Bp6COuahnNgC25Jpq4q0g";',
  'value.format' = 'json'
);

-- Step 3: Insert enriched data (calculate temp_delta)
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
  (max_temp - ambient_temp) AS temp_delta
FROM gridpulse_frames;

-- ============================================================
-- Notes:
-- - Credentials are pre-configured for your Confluent Cloud cluster
-- - Bootstrap servers: pkc-619z3.us-east1.gcp.confluent.cloud:9092
-- - API Key: 4EGTE4BCRVIA6V3L
-- - Resource ID: lkc-jp066q
-- - In Confluent Cloud Flink UI, credentials are auto-configured
--   (you may not need to specify them explicitly)
-- - temp_delta is calculated as: max_temp - ambient_temp
-- - UUID (event_id) is preserved for lineage tracking
-- ============================================================
