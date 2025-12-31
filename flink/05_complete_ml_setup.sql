-- ============================================================
-- GridPulse AI - Complete ML_PREDICT Setup
-- Step-by-step: Connection → Model → Query
-- ============================================================

-- STEP 1: Create connection to Vertex AI
-- This establishes authentication to your GCP project

CREATE CONNECTION vertex_ai_connection
WITH (
  'type' = 'vertex-ai',
  'project-id' = 'woodpecker-ai-480518',
  'location' = 'us-east5',
  'service-account-key' = '<YOUR_SERVICE_ACCOUNT_JSON_KEY>'
  -- Or use: 'authentication-type' = 'service-account'
);

-- Alternative connection syntax (if above doesn't work):
CREATE CONNECTION vertex_ai_connection
TYPE 'VERTEX_AI'
WITH (
  'project' = 'woodpecker-ai-480518',
  'location' = 'us-east5',
  'credentials' = '<PATH_TO_SERVICE_ACCOUNT_KEY>'
);

-- ============================================================

-- STEP 2: Register Gemini model using the connection
-- This tells Flink where to find your AI model

CREATE MODEL gemini_hotspot_detector
WITH CONNECTION vertex_ai_connection
WITH (
  'provider' = 'vertex-ai',
  'model-name' = 'gemini-1.5-flash-002',
  'model-type' = 'generative',
  'input-format' = 'text',
  'output-format' = 'json'
);

-- Alternative model registration:
CREATE MODEL gemini_hotspot_detector
WITH (
  'connection' = 'vertex_ai_connection',
  'model' = 'gemini-1.5-flash-002',
  'endpoint' = 'https://us-east5-aiplatform.googleapis.com/v1/projects/woodpecker-ai-480518/locations/us-east5/publishers/google/models/gemini-1.5-flash-002:predict'
);

-- ============================================================

-- STEP 3: Create anomalies output table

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

-- ============================================================

-- STEP 4: Use ML_PREDICT with registered model

INSERT INTO `gridpulse.anomalies`
SELECT 
  event_id,
  drone_id,
  ts,
  lat,
  lon,
  
  -- Call registered model
  ML_PREDICT(
    'gemini_hotspot_detector',  -- Use registered model name
    
    -- Input parameters
    MAP[
      'prompt', CONCAT(
        'You are a thermal imaging analyst. Analyze this power line thermal image. ',
        'Temperature delta: ', CAST(temp_delta AS STRING), '°C. ',
        'Ambient: ', CAST(ambient_temp AS STRING), '°C. ',
        'Max: ', CAST(max_temp AS STRING), '°C. ',
        'If delta > 25°C, likely hotspot. ',
        'Respond ONLY in JSON: ',
        '{"defect_type": "hotspot" or "normal", "risk_score": 0-100, "explanation": "brief text", "action": "recommendation"}'
      ),
      'image_url', image_url
    ]
  ) AS ai_response,
  
  -- Parse response
  JSON_VALUE(CAST(ai_response AS STRING), '$.defect_type') AS defect_type,
  CAST(JSON_VALUE(CAST(ai_response AS STRING), '$.risk_score') AS INT) AS risk_score,
  JSON_VALUE(CAST(ai_response AS STRING), '$.explanation') AS explanation,
  JSON_VALUE(CAST(ai_response AS STRING), '$.action') AS action
  
FROM `gridpulse.enriched`
WHERE temp_delta > 25;

-- ============================================================
-- NOTES:
-- 1. You may need to set up authentication in Confluent Cloud first
-- 2. Check Confluent docs for exact CREATE CONNECTION syntax
-- 3. Service account needs Vertex AI User role
-- ============================================================
