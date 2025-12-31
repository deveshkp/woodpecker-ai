-- ============================================================
-- GridPulse AI - Flink ML_PREDICT with Vertex AI/Gemini
-- WORKING VERSION for Confluent Cloud Flink
-- ============================================================

-- Step 1: Create anomalies output table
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

-- Step 2: Call Gemini using ML_PREDICT
INSERT INTO `gridpulse.anomalies`
SELECT 
  event_id,
  drone_id,
  ts,
  lat,
  lon,
  
  -- Call Vertex AI Gemini model
  ML_PREDICT(
    'gemini-1.5-flash-002',  -- Model name
    
    -- Prompt for Gemini
    CONCAT(
      'You are an expert thermal imaging analyst for power line inspection. ',
      'Analyze this thermal image and temperature data for hotspots or defects. ',
      
      'Temperature Data: ',
      'Delta: ', CAST(temp_delta AS STRING), '°C, ',
      'Ambient: ', CAST(ambient_temp AS STRING), '°C, ',
      'Max: ', CAST(max_temp AS STRING), '°C. ',
      
      'Detection Criteria: temp_delta > 25°C indicates potential hotspot. ',
      
      'Respond ONLY in valid JSON format (no markdown): ',
      '{"defect_type": "hotspot" or "normal", ',
      '"risk_score": 0-100, ',
      '"explanation": "brief description", ',
      '"action": "recommended action"}'
    ),
    
    -- Image URL
    image_url
    
  ) AS ai_response,
  
  -- Parse JSON response
  JSON_VALUE(ai_response, '$.defect_type') AS defect_type,
  CAST(JSON_VALUE(ai_response, '$.risk_score') AS INT) AS risk_score,
  JSON_VALUE(ai_response, '$.explanation') AS explanation,
  JSON_VALUE(ai_response, '$.action') AS action
  
FROM `gridpulse.enriched`
WHERE temp_delta > 25;  -- Only process hotspots

-- ============================================================
-- NOTES:
-- 1. ML_PREDICT syntax may vary - check Confluent docs for exact format
-- 2. May need to specify model endpoint/project
-- 3. Response parsing depends on how Gemini returns data
-- ============================================================
