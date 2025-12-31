-- ============================================================
-- GridPulse AI - Async ML_PREDICT Call
-- Error: "Code generation should only be done with async calls"
-- Solution: Create a separate async statement or use different syntax
-- ============================================================

-- OPTION 1: Create a materialized view with async processing
CREATE MATERIALIZED VIEW hotspot_ai_analysis AS
SELECT 
  event_id,
  drone_id,
  ts,
  lat,
  lon,
  temp_delta,
  ambient_temp,
  max_temp,
  image_url,
  
  -- Async ML_PREDICT
  (ML_PREDICT(
    'gemini_hotspot_detector',
    CONCAT(
      '{"contents":[{"parts":[',
      '{"text":"Analyze thermal image. Temp delta: ', CAST(temp_delta AS STRING), ' °C. ',
      'Respond in JSON: {\\"defect_type\\": \\"hotspot\\" or \\"normal\\", \\"risk_score\\": 0-100, \\"explanation\\": \\"text\\", \\"action\\": \\"text\\"}"},',
      '{"fileData":{"mimeType":"image/png","fileUri":"', image_url, '"}}',
      ']}]}'
    )
  )).`response` AS ai_response
  
FROM `gridpulse.enriched`
WHERE temp_delta > 25;

-- Then insert from the materialized view
INSERT INTO `gridpulse.anomalies`
SELECT * FROM hotspot_ai_analysis;

-- ============================================================
-- OPTION 2: Use table-valued function syntax (if supported)
-- ============================================================

-- OPTION 3: Create a continuous query (streaming job)
CREATE TABLE `gridpulse.anomalies_raw` (
  event_id STRING,
  drone_id STRING,
  ts BIGINT,
  lat DOUBLE,
  lon DOUBLE,
  temp_delta DOUBLE,
  image_url STRING,
  ai_response STRING
) WITH (
  'connector' = 'kafka',
  'topic' = 'gridpulse.anomalies',
  'value.format' = 'json'
);

-- Continuous streaming query
INSERT INTO `gridpulse.anomalies_raw`
SELECT 
  event_id,
  drone_id,
  ts,
  lat,
  lon,
  temp_delta,
  image_url,
  
  (ML_PREDICT(
    'gemini_hotspot_detector',
    CONCAT(
      '{"contents":[{"parts":[',
      '{"text":"Analyze thermal image. Temp delta: ', CAST(temp_delta AS STRING), ' °C. ',
      'Respond in JSON: {\\"defect_type\\": \\"hotspot\\" or \\"normal\\", \\"risk_score\\": 0-100}"},',
      '{"fileData":{"mimeType":"image/png","fileUri":"', image_url, '"}}',
      ']}]}'
    )
  )).`response` AS ai_response
  
FROM `gridpulse.enriched`
WHERE temp_delta > 25;

-- ============================================================
-- This error suggests Confluent Cloud wants async/streaming mode
-- Not batch INSERT with LIMIT
-- ============================================================
