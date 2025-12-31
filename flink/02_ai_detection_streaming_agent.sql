-- ============================================================
-- GridPulse AI - Flink AI Detection with Gemini
-- Using Flink Streaming Agents (ML_PREDICT)
-- ============================================================
-- Purpose: Filter hotspots (temp_delta > 25), call Gemini AI,
--          write anomalies to gridpulse.anomalies
-- ============================================================

-- OPTION 1: Direct INSERT with AI Model (if ML_PREDICT is available)
-- Note: This may require Flink 1.18+ with AI/ML extensions

INSERT INTO `gridpulse.anomalies`
SELECT 
  event_id,
  drone_id,
  ts,
  lat,
  lon,
  
  -- Call Gemini AI Model for hotspot detection
  -- Note: Syntax may vary based on Flink version and AI integration
  ML_PREDICT(
    'gemini-1.5-flash-002',  -- Model name
    CONCAT(
      'Analyze this thermal image for hotspots. ',
      'Temperature delta: ', CAST(temp_delta AS STRING), '°C. ',
      'Image: ', image_url, '. ',
      'Respond in JSON: {"defect_type": "hotspot|normal", "risk_score": 0-100, "explanation": "...", "action": "..."}'
    ),
    image_url
  ) AS ai_result,
  
  -- Extract fields from AI result
  -- This is pseudo-code - actual extraction depends on Flink AI implementation
  JSON_VALUE(ai_result, '$.defect_type') AS defect_type,
  CAST(JSON_VALUE(ai_result, '$.risk_score') AS INT) AS risk_score,
  JSON_VALUE(ai_result, '$.explanation') AS explanation,
  JSON_VALUE(ai_result, '$.action') AS action

FROM `gridpulse.enriched`
WHERE temp_delta > 25;  -- Only process hotspots

-- ============================================================
-- NOTES:
-- ============================================================
-- 1. ML_PREDICT may not be available in Confluent Cloud Flink yet
-- 2. Alternative: Use Flink User-Defined Function (UDF) or HTTP connector
-- 3. If ML_PREDICT doesn't work, we'll use the Python consumer approach
-- 4. This is the "ideal" solution for true streaming AI
-- ============================================================
