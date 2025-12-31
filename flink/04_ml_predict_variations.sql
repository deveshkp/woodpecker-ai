-- ============================================================
-- GridPulse AI - ML_PREDICT with Full Model Path
-- Alternative syntax with complete model specification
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

-- Step 2: Use ML_PREDICT with full Vertex AI model path
INSERT INTO `gridpulse.anomalies`
SELECT 
  event_id,
  drone_id,
  ts,
  lat,
  lon,
  
  -- Option A: Full model path
  ML_PREDICT(
    'projects/woodpecker-ai-480518/locations/us-east5/publishers/google/models/gemini-1.5-flash-002',
    MAP[
      'prompt', CONCAT(
        'Analyze this thermal image for power line hotspots. ',
        'Temperature delta: ', CAST(temp_delta AS STRING), '°C. ',
        'Ambient: ', CAST(ambient_temp AS STRING), '°C. ',
        'Max: ', CAST(max_temp AS STRING), '°C. ',
        'Respond in JSON: {"defect_type": "hotspot" or "normal", "risk_score": 0-100, "explanation": "brief", "action": "recommendation"}'
      ),
      'image', image_url,
      'temperature_delta', temp_delta,
      'ambient_temperature', ambient_temp,
      'max_temperature', max_temp
    ]
  ) AS prediction
  
FROM `gridpulse.enriched`
WHERE temp_delta > 25;

-- ============================================================
-- If above doesn't work, try these variations:
-- ============================================================

-- Variation 1: Simple function call
-- ML_PREDICT('gemini-1.5-flash-002', prompt_text, image_url)

-- Variation 2: With configuration
-- ML_PREDICT(
--   model_name := 'gemini-1.5-flash-002',
--   prompt := '...',
--   image := image_url,
--   project := 'woodpecker-ai-480518',
--   location := 'us-east5'
-- )

-- Variation 3: JSON input
-- ML_PREDICT(
--   'gemini-1.5-flash-002',
--   JSON_OBJECT(
--     'prompt': '...',
--     'image_url': image_url
--   )
-- )
