-- ============================================================
-- GridPulse AI - Single Step ML_PREDICT (Simplest)
-- Store raw AI response first, parse later
-- ============================================================

-- Create anomalies table with raw response
CREATE TABLE `gridpulse.anomalies` (
  event_id STRING,
  drone_id STRING,
  ts BIGINT,
  lat DOUBLE,
  lon DOUBLE,
  temp_delta DOUBLE,
  ai_response STRING
);

-- Insert with ML_PREDICT - just store the raw response
INSERT INTO `gridpulse.anomalies`
SELECT 
  event_id,
  drone_id,
  ts,
  lat,
  lon,
  temp_delta,
  
  -- Call Gemini and store raw response
  ML_PREDICT(
    'gemini_hotspot_detector',
    CONCAT(
      'You are a thermal imaging expert. ',
      'Analyze this power line thermal image. ',
      'Temperature delta: ', CAST(temp_delta AS STRING), ' °C. ',
      'Ambient: ', CAST(ambient_temp AS STRING), ' °C. ',
      'Max: ', CAST(max_temp AS STRING), ' °C. ',
      'If delta > 25°C, likely hotspot. ',
      'Respond ONLY in JSON format: ',
      '{"defect_type": "hotspot" or "normal", ',
      '"risk_score": 0-100, ',
      '"explanation": "brief description", ',
      '"action": "recommended action"}. ',
      'Image: ', image_url
    )
  ) AS ai_response
  
FROM `gridpulse.enriched`
WHERE temp_delta > 25
LIMIT 10;  -- Start with 10 for testing

-- ============================================================
-- Then query the results to see what AI returned:
-- SELECT * FROM `gridpulse.anomalies` LIMIT 5;
-- ============================================================

-- Once you see the response format, we can parse it properly!
