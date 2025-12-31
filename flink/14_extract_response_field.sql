-- ============================================================
-- GridPulse AI - Fixed for ROW<response STRING> output
-- ML_PREDICT returns ROW type, need to extract 'response' field
-- ============================================================

-- Step 1: Create anomalies table with correct type
CREATE TABLE `gridpulse.anomalies` (
  event_id STRING,
  drone_id STRING,
  ts BIGINT,
  lat DOUBLE,
  lon DOUBLE,
  temp_delta DOUBLE,
  ambient_temp DOUBLE,
  max_temp DOUBLE,
  image_url STRING,
  ai_response STRING
);

-- Step 2: Call ML_PREDICT and extract the 'response' field from ROW
INSERT INTO `gridpulse.anomalies`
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
  
  -- ML_PREDICT returns ROW<response STRING>, extract the response field
  (ML_PREDICT(
    'gemini_hotspot_detector',
    CONCAT(
      '{"contents":[{"parts":[',
      '{"text":"You are a thermal imaging expert. Analyze this power line thermal image. ',
      'Temperature delta: ', CAST(temp_delta AS STRING), ' °C. ',
      'Ambient: ', CAST(ambient_temp AS STRING), ' °C. ',
      'Max: ', CAST(max_temp AS STRING), ' °C. ',
      'If delta > 25°C, likely hotspot. ',
      'Respond ONLY in JSON: {\\"defect_type\\": \\"hotspot\\" or \\"normal\\", \\"risk_score\\": 0-100, \\"explanation\\": \\"brief text\\", \\"action\\": \\"recommendation\\"}"},',
      '{"fileData":{"mimeType":"image/png","fileUri":"', image_url, '"}}',
      ']}]}'
    )
  )).`response` AS ai_response  -- Extract 'response' field from ROW
  
FROM `gridpulse.enriched`
WHERE temp_delta > 25
LIMIT 5;

-- ============================================================
-- Step 3: Check results
-- SELECT * FROM `gridpulse.anomalies` LIMIT 5;
-- ============================================================
