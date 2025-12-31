-- ============================================================
-- GridPulse AI - Simplified ML_PREDICT with String JSON
-- Using CONCAT to build JSON (Flink doesn't support JSON_OBJECT)
-- ============================================================

-- Step 1: Create anomalies table (if not exists)
CREATE TABLE `gridpulse.anomalies` (
  event_id STRING,
  drone_id STRING,
  ts BIGINT,
  lat DOUBLE,
  lon DOUBLE,
  ai_response STRING,
  defect_type STRING,
  risk_score INT,
  explanation STRING,
  action STRING
);

-- Step 2: Use ML_PREDICT with simple string JSON
INSERT INTO `gridpulse.anomalies`
SELECT 
  event_id,
  drone_id,
  ts,
  lat,
  lon,
  
  -- Call Gemini with JSON string
  ML_PREDICT(
    'gemini_hotspot_detector',
    CONCAT(
      '{',
      '"contents": [{',
      '"parts": [{',
      '"text": "You are a thermal imaging analyst. Temperature delta: ', CAST(temp_delta AS STRING), ' degrees. ',
      'Ambient: ', CAST(ambient_temp AS STRING), ' degrees. ',
      'Max: ', CAST(max_temp AS STRING), ' degrees. ',
      'Analyze if this is a hotspot (delta > 25 indicates hotspot). ',
      'Respond ONLY in JSON: {\\"defect_type\\": \\"hotspot\\" or \\"normal\\", \\"risk_score\\": 0-100, \\"explanation\\": \\"text\\", \\"action\\": \\"text\\"}"',
      '}, {',
      '"fileData": {"mimeType": "image/png", "fileUri": "', image_url, '"}',
      '}]',
      '}]',
      '}'
    )
  ) AS ai_response,
  
  -- Try to parse response (may need adjustment)
  REGEXP_EXTRACT(ai_response, '"defect_type"\\s*:\\s*"([^"]+)"', 1) AS defect_type,
  CAST(REGEXP_EXTRACT(ai_response, '"risk_score"\\s*:\\s*(\\d+)', 1) AS INT) AS risk_score,
  REGEXP_EXTRACT(ai_response, '"explanation"\\s*:\\s*"([^"]+)"', 1) AS explanation,
  REGEXP_EXTRACT(ai_response, '"action"\\s*:\\s*"([^"]+)"', 1) AS action
  
FROM `gridpulse.enriched`
WHERE temp_delta > 25
LIMIT 5;  -- Start with just 5 to test

-- ============================================================
-- If above doesn't work, try even simpler:
-- ============================================================
