-- ============================================================
-- GridPulse AI - Step 2: Register Gemini Model
-- Run AFTER connection is created
-- ============================================================

-- Attempt 1: Register model with connection
CREATE MODEL `gemini_detector` WITH (
  'task' = 'text_generation',
  'provider' = 'vertexai',
  'vertexai.project' = 'woodpecker-ai-480518',
  'vertexai.location' = 'us-east5',
  'vertexai.model' = 'gemini-1.5-flash-002',
  'vertexai.connection' = 'vertex_ai_conn'
);

-- Attempt 2: Direct model registration
CREATE MODEL gemini_detector WITH (
  'provider' = 'vertex-ai',
  'model.name' = 'gemini-1.5-flash-002',
  'model.endpoint' = 'https://us-east5-aiplatform.googleapis.com/v1/projects/woodpecker-ai-480518/locations/us-east5/publishers/google/models/gemini-1.5-flash-002:generateContent'
);

-- Attempt 3: Simple format
CREATE MODEL gemini_detector
OPTIONS (
  'provider' = 'vertexai',
  'project' = 'woodpecker-ai-480518',
  'location' = 'us-east5',
  'model' = 'gemini-1.5-flash-002'
);

-- ============================================================
-- After creating model, verify:
SHOW MODELS;
DESCRIBE MODEL gemini_detector;
-- ============================================================
