-- ============================================================
-- GridPulse AI - Flink Streaming Agent for Gemini AI
-- ATTEMPT 2: Using Flink SQL MODEL syntax
-- ============================================================

-- Step 1: Register Vertex AI model (if supported)
CREATE MODEL gemini_hotspot_detector
WITH (
  'provider' = 'vertex-ai',
  'project' = 'woodpecker-ai-480518',
  'location' = 'us-east5',
  'model' = 'gemini-1.5-flash-002',
  'endpoint' = 'https://us-east5-aiplatform.googleapis.com/v1/projects/woodpecker-ai-480518/locations/us-east5/publishers/google/models/gemini-1.5-flash-002:predict'
);

-- Step 2: Use model in query
INSERT INTO `gridpulse.anomalies`
SELECT 
  event_id,
  drone_id,
  ts,
  lat,
  lon,
  
  -- Call model
  MODEL_PREDICT(
    'gemini_hotspot_detector',
    MAP[
      'prompt', CONCAT(
        'Analyze thermal image for hotspots. ',
        'Temp delta: ', CAST(temp_delta AS STRING), '°C. ',
        'Image: ', image_url, '. ',
        'Return JSON: {"defect_type": "hotspot|normal", "risk_score": 0-100, "explanation": "text", "action": "text"}'
      ),
      'image_url', image_url
    ]
  ) AS prediction,
  
  prediction.defect_type AS defect_type,
  prediction.risk_score AS risk_score,
  prediction.explanation AS explanation,
  prediction.action AS action
  
FROM `gridpulse.enriched`
WHERE temp_delta > 25;

-- ============================================================
-- EXPECTED RESULT: This will also likely fail
-- Confluent Cloud Flink doesn't support CREATE MODEL yet
-- ============================================================
