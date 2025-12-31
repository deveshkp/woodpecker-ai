-- ============================================================
-- GridPulse AI - Step 1: Create Vertex AI Connection
-- Try this in Confluent Cloud Flink
-- ============================================================

-- Attempt 1: Standard connection syntax
CREATE CONNECTION vertexai_gemini_conn WITH (
  'type' = 'vertexai',
  -- The endpoint must be the full path to the model resource
  'endpoint' = 'https://us-central1-aiplatform.googleapis.com/v1/projects/woodpecker-ai-480518/locations/us-central1/publishers/google/models/gemini-1.5-flash-001:generateContent',
  'service-key' = '*****'
);

-- If above fails, try these variations:

-- Attempt 2: With authentication
CREATE CONNECTION `vertex_ai_conn` WITH (
  'type' = 'vertex-ai',
  'gcp.project.id' = 'woodpecker-ai-480518',
  'gcp.location' = 'us-east5',
  'gcp.credentials.provider' = 'default'
);

-- Attempt 3: Simple format
CREATE CONNECTION vertex_ai_conn
TYPE VERTEXAI
OPTIONS (
  'project' 'woodpecker-ai-480518',
  'location' 'us-east5'
);

-- ============================================================
-- After creating connection, verify:
SHOW CONNECTIONS;
-- ============================================================


CREATE MODEL `default`.`cluster_0`.`gemini_hotspot_detector`
INPUT(payload STRING)       -- Renamed to 'payload' to be clear it contains JSON
OUTPUT(response STRING)     -- Renamed to 'response' because it's not sentiment
COMMENT 'gemini_hotspot_detector'
WITH (
  'provider' = 'vertexai',
  'vertexai.connection' = 'vertexai_gemini_conn',
  'task' = 'text_generation',
  'vertexai.model_version' = 'gemini-1.5-flash-001',
  
  -- CRITICAL: This allows you to pass the JSON structure with the image URL/Bytes
  'vertexai.input_content_type' = 'application/json',
  
  -- Optional: Make the system prompt about the persona, not the specific action
  'VERTEXAI.SYSTEM_PROMPT' = 'You are an expert at analyzing thermal camera imagery for safety anomalies.'
);