-- ============================================================
-- GridPulse AI - What to Try in Confluent Cloud Flink
-- TEST THESE QUERIES IN ORDER
-- ============================================================

-- TEST 1: Check if ML functions are available
-- Try this first:
SHOW FUNCTIONS;
-- Look for: ML_PREDICT, VERTEX_AI_PREDICT, MODEL_PREDICT

-- TEST 2: Check if USER-DEFINED FUNCTIONS work
-- Try creating a simple UDF:
CREATE FUNCTION test_udf AS 'org.example.MyUDF';
-- Expected: Error (UDFs not supported in Confluent Cloud)

-- TEST 3: Check available connectors
SHOW CONNECTORS;
-- Look for: http, rest-api, or any ML connectors

-- ============================================================
-- IF ALL TESTS FAIL: Use Python consumer approach
-- ============================================================

-- Simplified Flink approach (no AI, just filtering):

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

-- This won't work without AI, but shows the structure:
INSERT INTO `gridpulse.anomalies`
SELECT 
  event_id,
  drone_id,
  ts,
  lat,
  lon,
  
  -- Fallback: Simple rule-based detection (no AI)
  CASE 
    WHEN temp_delta > 40 THEN 'hotspot'
    WHEN temp_delta > 25 THEN 'warning'
    ELSE 'normal'
  END AS defect_type,
  
  -- Simple risk score calculation
  CAST(LEAST(100, temp_delta * 2) AS INT) AS risk_score,
  
  -- Simple explanation
  CONCAT('Temperature delta: ', CAST(temp_delta AS STRING), '°C') AS explanation,
  
  -- Simple action
  CASE 
    WHEN temp_delta > 40 THEN 'URGENT - Dispatch crew immediately'
    WHEN temp_delta > 25 THEN 'Monitor closely'
    ELSE 'Continue normal operations'
  END AS action
  
FROM `gridpulse.enriched`
WHERE temp_delta > 25;

-- ============================================================
-- CONCLUSION:
-- Without ML_PREDICT support, we MUST use Python consumer
-- The above is just a simple rule-based fallback
-- ============================================================
