-- ============================================================
-- GridPulse AI - Correct ML_PREDICT for GEMINI-GENERATE Format
-- Based on model definition: INPUT (request_json STRING)
-- ============================================================

-- Step 1: Create anomalies table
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

-- Step 2: Call ML_PREDICT with proper GEMINI-GENERATE JSON format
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
  
  -- Call Gemini with GEMINI-GENERATE format JSON string
  ML_PREDICT(
    'gemini_hotspot_detector',
    
    -- Build JSON string for GEMINI-GENERATE format
    CONCAT(
      '{"contents":[{"parts":[',
      '{"text":"You are an expert thermal imaging analyst for power line inspection. ',
      'Analyze this thermal image and temperature data for hotspots or defects.\\n\\n',
      'Temperature Data:\\n',
      '- Delta: ', CAST(temp_delta AS STRING), ' °C\\n',
      '- Ambient: ', CAST(ambient_temp AS STRING), ' °C\\n',
      '- Max: ', CAST(max_temp AS STRING), ' °C\\n',
      '- Location: (', CAST(lat AS STRING), ', ', CAST(lon AS STRING), ')\\n\\n',
      'Detection Criteria: temp_delta > 25°C indicates potential electrical fault/hotspot.\\n\\n',
      'Respond ONLY in valid JSON format (no markdown): ',
      '{\\\"defect_type\\\": \\\"hotspot\\\" or \\\"normal\\\", ',
      '\\\"risk_score\\\": 0-100, ',
      '\\\"explanation\\\": \\\"brief description\\\", ',
      '\\\"action\\\": \\\"recommended action\\\"}"},',
      '{"fileData":{"mimeType":"image/png","fileUri":"', image_url, '"}}',
      ']}]}'
    )
  ) AS ai_response
  
FROM `gridpulse.enriched`
WHERE temp_delta > 25
LIMIT 5;  -- Test with 5 hotspots first

-- ============================================================
-- Step 3: Check results
-- SELECT * FROM `gridpulse.anomalies` LIMIT 5;
-- ============================================================

-- Once working, we can parse the response and add proper columns
