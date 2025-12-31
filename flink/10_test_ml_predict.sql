-- ============================================================
-- GridPulse AI - Simplest ML_PREDICT Test
-- Test what format gemini_hotspot_detector actually expects
-- ============================================================

-- TEST 1: See what your model expects
DESCRIBE MODEL gemini_hotspot_detector;

-- TEST 2: Try the simplest possible call
SELECT 
  event_id,
  temp_delta,
  image_url,
  
  -- Simplest format: just pass a string
  ML_PREDICT(
    'gemini_hotspot_detector',
    'What is in this image?'
  ) AS test_response
  
FROM `gridpulse.enriched`
WHERE temp_delta > 25
LIMIT 1;

-- TEST 3: If that works, try with image
SELECT 
  event_id,
  temp_delta,
  
  -- Try passing prompt as single string (model expects request_json VARCHAR)
  ML_PREDICT(
    'gemini_hotspot_detector',
    CONCAT('{"prompt": "Analyze this thermal image. Temperature delta: ', CAST(temp_delta AS STRING), ' degrees.", "image_url": "', image_url, '"}')
  ) AS ai_response
  
FROM `gridpulse.enriched`
WHERE temp_delta > 25
LIMIT 1;

-- TEST 4: Check what the model definition says about input format
-- Your model has: INPUT (`request_json` VARCHAR(2147483647))
-- So it expects a single string column called request_json

-- Try this format:
SELECT 
  event_id,
  ML_PREDICT('gemini_hotspot_detector', image_url) AS response
FROM `gridpulse.enriched`
WHERE temp_delta > 25
LIMIT 1;

-- ============================================================
-- IMPORTANT: Run DESCRIBE MODEL first to see exact input format!
-- ============================================================
