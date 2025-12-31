# Using ML_PREDICT in Confluent Cloud Flink

Great! Since ML_PREDICT exists, let's use it properly.

## Step-by-Step Setup

### Step 1: Check ML_PREDICT Documentation

In Confluent Cloud Flink, run:

```sql
DESCRIBE FUNCTION ML_PREDICT;
```

This will show you the exact syntax. Look for:
- Required parameters
- How to specify model path
- How to pass image URLs
- Response format

### Step 2: Check Available Models

Try:

```sql
SHOW MODELS;
```

Or check if you need to register the Vertex AI model first.

### Step 3: Test ML_PREDICT with Simple Query

Try a simple test first:

```sql
SELECT 
  event_id,
  temp_delta,
  ML_PREDICT(
    'gemini-1.5-flash-002',
    'Describe this image',
    image_url
  ) AS ai_response
FROM `gridpulse.enriched`
LIMIT 1;
```

### Step 4: Once You Know the Syntax

Use one of these files:
- `flink/04_ml_predict_working.sql` - Standard syntax
- `flink/04_ml_predict_variations.sql` - Alternative syntaxes

## Common ML_PREDICT Patterns

### Pattern 1: Simple (model, prompt, image)
```sql
ML_PREDICT('model-name', 'prompt text', image_url)
```

### Pattern 2: With MAP parameters
```sql
ML_PREDICT(
  'model-name',
  MAP['prompt', 'text', 'image', image_url]
)
```

### Pattern 3: Full path
```sql
ML_PREDICT(
  'projects/PROJECT/locations/LOCATION/models/MODEL',
  prompt,
  image
)
```

### Pattern 4: JSON format
```sql
ML_PREDICT(
  'model-name',
  JSON_OBJECT('prompt': 'text', 'image_url': image_url)
)
```

## What to Try NOW:

1. **Run in Flink SQL Workspace:**
```sql
DESCRIBE FUNCTION ML_PREDICT;
```

2. **Share the output with me** - I'll create the exact SQL you need

3. **Or try this test query:**
```sql
SELECT 
  event_id,
  ML_PREDICT(
    'gemini-1.5-flash-002',
    'What is in this image?',
    image_url
  ) AS test_response
FROM `gridpulse.enriched`
WHERE temp_delta > 25
LIMIT 1;
```

## Expected Configuration Needs

You may need to:
1. **Set up Model Registry** - Register Vertex AI endpoint
2. **Configure Authentication** - Link GCP credentials
3. **Specify Project/Location** - Tell Flink where your Gemini model is

**Run `DESCRIBE FUNCTION ML_PREDICT;` and share the output!** Then I'll give you the exact working SQL. 🚀
