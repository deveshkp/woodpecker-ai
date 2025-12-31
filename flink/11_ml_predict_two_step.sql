-- ============================================================
-- GridPulse AI - Working ML_PREDICT Query
-- Two-step approach: First get AI response, then parse it
-- ============================================================

-- Step 1: Create a view with AI responses
CREATE VIEW hotspot_ai_responses AS
SELECT 
  event_id,
  drone_id,
  ts,
  lat,
  lon,
  temp_delta,
  ambient_temp,
  max_temp,
  
  -- Call Gemini - store raw response
  ML_PREDICT(
    'gemini_hotspot_detector',
    CONCAT(
      'Analyze this thermal image for power line hotspots. ',
      'Temperature delta: ', CAST(temp_delta AS STRING), ' degrees Celsius. ',
      'Ambient: ', CAST(ambient_temp AS STRING), ' degrees. ',
      'Max: ', CAST(max_temp AS STRING), ' degrees. ',
      'Delta > 25 indicates potential hotspot. ',
      'Respond in JSON: {"defect_type": "hotspot" or "normal", "risk_score": 0-100, "explanation": "brief text", "action": "recommendation"}. ',
      'Image URL: ', image_url
    )
  ) AS ai_response
  
FROM `gridpulse.enriched`
WHERE temp_delta > 25;

-- Step 2: Create anomalies table from the view
CREATE TABLE `gridpulse.anomalies` (
  event_id STRING,
  drone_id STRING,
  ts BIGINT,
  lat DOUBLE,
  lon DOUBLE,
  defect_type STRING,
  risk_score INT,
  explanation STRING,
  action STRING,
  raw_ai_response STRING
);

-- Step 3: Insert parsed results
INSERT INTO `gridpulse.anomalies`
SELECT 
  event_id,
  drone_id,
  ts,
  lat,
  lon,
  
  -- Parse JSON response
  REGEXP_EXTRACT(ai_response, '"defect_type"[:\s]+"([^"]+)"', 1) AS defect_type,
  CAST(REGEXP_EXTRACT(ai_response, '"risk_score"[:\s]+(\d+)', 1) AS INT) AS risk_score,
  REGEXP_EXTRACT(ai_response, '"explanation"[:\s]+"([^"]+)"', 1) AS explanation,
  REGEXP_EXTRACT(ai_response, '"action"[:\s]+"([^"]+)"', 1) AS action,
  
  ai_response AS raw_ai_response
  
FROM hotspot_ai_responses;

-- ============================================================
-- Alternative: Single query without view (simpler for testing)
-- ============================================================
