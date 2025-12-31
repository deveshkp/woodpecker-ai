-- ============================================================
-- GridPulse AI - AI Detection using gemini_hotspot_detector
-- Using the model YOU created in Confluent Cloud
-- ============================================================

-- Step 1: Create anomalies output table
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

-- Step 2: Use ML_PREDICT with your gemini_hotspot_detector model
INSERT INTO `gridpulse.anomalies`
SELECT 
  event_id,
  drone_id,
  ts,
  lat,
  lon,
  
  -- Call Gemini using ML_PREDICT
  ML_PREDICT(
    'gemini_hotspot_detector',
    
    -- Build JSON request for Gemini (GEMINI-GENERATE format)
    JSON_OBJECT(
      'contents', ARRAY[
        JSON_OBJECT(
          'parts', ARRAY[
            JSON_OBJECT(
              'text', CONCAT(
                'You are an expert thermal imaging analyst for power line inspection. ',
                'Analyze this thermal image and temperature data for hotspots or defects. ',
                
                'Temperature Data:\n',
                '- Delta: ', CAST(temp_delta AS STRING), '°C\n',
                '- Ambient: ', CAST(ambient_temp AS STRING), '°C\n',
                '- Max: ', CAST(max_temp AS STRING), '°C\n',
                '- Location: (', CAST(lat AS STRING), ', ', CAST(lon AS STRING), ')\n\n',
                
                'Detection Criteria: temp_delta > 25°C indicates potential electrical fault/hotspot.\n\n',
                
                'Your Task:\n',
                '1. Analyze the thermal image for hotspots, bright spots, or temperature anomalies\n',
                '2. Determine defect_type: "hotspot" (if critical), "warning" (if moderate), or "normal"\n',
                '3. Assign risk_score: 0-100 (100 = critical, 80+ = high risk, 50-79 = moderate, <50 = low)\n',
                '4. Provide brief explanation\n',
                '5. Recommend action\n\n',
                
                'Respond ONLY in valid JSON format (no markdown, no code blocks):\n',
                '{"defect_type": "hotspot|warning|normal", "risk_score": 0-100, "explanation": "brief text", "action": "recommendation"}\n\n',
                
                'Example: {"defect_type": "hotspot", "risk_score": 95, "explanation": "Critical hotspot at 35°C delta, bright thermal signature", "action": "URGENT - Dispatch crew immediately"}'
              )
            ),
            JSON_OBJECT(
              'fileData', JSON_OBJECT(
                'mimeType', 'image/png',
                'fileUri', image_url
              )
            )
          ]
        )
      ]
    )
  ) AS ai_response,
  
  -- Parse JSON response from Gemini
  JSON_VALUE(ai_response, '$.defect_type') AS defect_type,
  CAST(JSON_VALUE(ai_response, '$.risk_score') AS INT) AS risk_score,
  JSON_VALUE(ai_response, '$.explanation') AS explanation,
  JSON_VALUE(ai_response, '$.action') AS action
  
FROM `gridpulse.enriched`
WHERE temp_delta > 25;  -- Only process potential hotspots

-- ============================================================
-- NOTES:
-- 1. This uses the GEMINI-GENERATE format you specified
-- 2. Passes both text prompt AND image URL
-- 3. Filters to only hotspots (temp_delta > 25) to save AI costs
-- 4. Parses JSON response from Gemini
-- ============================================================
