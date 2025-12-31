-- ============================================================
-- GridPulse AI - Flink Streaming Agent for Gemini AI
-- ATTEMPT 1: Using ML_PREDICT (may not work in Confluent Cloud)
-- ============================================================

-- Step 1: Create anomalies table
CREATE TABLE `gridpulse.anomalies` (
  event_id STRING,
  drone_id STRING,
  ts BIGINT,
  lat DOUBLE,
  lon DOUBLE,
  defect_type STRING,
  risk_score INT,
  explanation STRING,
  action STRING
);

-- Step 2: Call Gemini AI using ML_PREDICT
INSERT INTO `gridpulse.anomalies`
SELECT 
  event_id,
  drone_id,
  ts,
  lat,
  lon,
  
  -- Try to call Vertex AI model
  -- Note: This syntax is experimental and may not work
  VERTEX_AI_PREDICT(
    'projects/woodpecker-ai-480518/locations/us-east5/publishers/google/models/gemini-1.5-flash-002',
    CONCAT(
      '{"instances": [{"prompt": "Analyze this thermal image for power line hotspots. ',
      'Temperature delta: ', CAST(temp_delta AS STRING), '°C. ',
      'Ambient: ', CAST(ambient_temp AS STRING), '°C. ',
      'Max: ', CAST(max_temp AS STRING), '°C. ',
      'Image URL: ', image_url, '. ',
      'Respond in JSON with fields: defect_type (hotspot/normal), risk_score (0-100), ',
      'explanation (brief), action (recommended action). ',
      'If delta > 25°C, likely hotspot."}]}'
    )
  ) AS ai_response,
  
  -- Extract fields from response (pseudo-code)
  JSON_VALUE(ai_response, '$.predictions[0].defect_type') AS defect_type,
  CAST(JSON_VALUE(ai_response, '$.predictions[0].risk_score') AS INT) AS risk_score,
  JSON_VALUE(ai_response, '$.predictions[0].explanation') AS explanation,
  JSON_VALUE(ai_response, '$.predictions[0].action') AS action
  
FROM `gridpulse.enriched`
WHERE temp_delta > 25;

-- ============================================================
-- EXPECTED RESULT: This will likely fail with error like:
-- "Function VERTEX_AI_PREDICT is not defined"
-- or
-- "ML_PREDICT is not supported"
-- ============================================================
