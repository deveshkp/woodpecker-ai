# Milestone 2: Data Simulator - COMPLETE ✅

## What Was Built

### Core Components

1. **GCS Helper** (`simulator/gcs_helper.py`)
   - Generates signed URLs for thermal images
   - Supports batch URL generation for all 34 images
   - 1-hour expiration for security
   - Error handling for missing images

2. **Event Generator** (`simulator/event_generator.py`)
   - Generates realistic drone telemetry events
   - UUID generation for each event (using Python `uuid` library)
   - Simulates realistic flight path (GPS coordinates)
   - Temperature logic:
     - Normal events: temp_delta < 25°C
     - Hotspot events: temp_delta > 25°C
     - wpi_12.png always triggers hotspot (30-50°C delta)
   - Random hotspot injection (15% probability)
   - Cycles through all 34 images

3. **Kafka Producer** (`simulator/kafka_producer.py`)
   - Connects to Confluent Cloud using SASL_SSL
   - Sends events to `gridpulse.frames` topic
   - Async delivery with callbacks
   - Error handling and retry logic
   - Statistics tracking (sent, errors, success rate)

4. **Main Simulator** (`simulator/drone_simulator.py`)
   - Orchestrates all components
   - Configurable runtime and event rate
   - Connection testing mode
   - Real-time statistics
   - Graceful shutdown

### Configuration

5. **Simulator Config** (`config/simulator_config.yaml`)
   - Event rate: 10 events/second
   - Runtime: 90 seconds (demo)
   - Hotspot probability: 15%
   - Designated hotspot image: wpi_12.png
   - Flight path starting point
   - Logging settings

### Testing

6. **Unit Tests** (`tests/test_event_generator.py`)
   - UUID uniqueness test
   - Temperature logic test
   - Hotspot image test (wpi_12.png)
   - Event schema validation

### Scripts

7. **Run Script** (`run_simulator.sh`)
   - Easy simulator execution
   - Multiple modes: test, quick, full
   - Virtual environment check
   - Configuration validation

## How to Use

### 1. Set Up Environment (if not done)

```bash
./setup.sh
source venv/bin/activate
```

### 2. Test Connection

```bash
./run_simulator.sh test
```

This will:
- Test GCS connection and signed URL generation
- Test Kafka connection
- Send a test event

### 3. Quick Test (10 seconds)

```bash
./run_simulator.sh quick
```

Runs a quick 10-second simulation with 5 events/second.

### 4. Full Simulation (90 seconds)

```bash
./run_simulator.sh
```

Or with custom parameters:

```bash
./run_simulator.sh 60 15  # 60 seconds, 15 events/sec
```

### 5. Run Unit Tests

```bash
python tests/test_event_generator.py
```

## Event Schema

Events sent to `gridpulse.frames` topic:

```json
{
  "event_id": "123e4567-e89b-12d3-a456-426614174000",
  "drone_id": "GRID-001",
  "ts": 1735689231000,
  "lat": 40.7580,
  "lon": -73.9855,
  "ambient_temp": 22.0,
  "max_temp": 48.5,
  "image_url": "https://storage.googleapis.com/wp-ai-bucket/photos/thermal_images/wpi_12.png?X-Goog-Algorithm=..."
}
```

## Key Features

✅ **UUID Generation**: Every event has unique UUID for lineage tracking  
✅ **Signed URLs**: Secure 1-hour expiration for GCS images  
✅ **Hotspot Logic**: wpi_12.png always triggers hotspot (temp_delta > 30°C)  
✅ **Random Hotspots**: 15% of other events are hotspots  
✅ **Realistic Flight Path**: GPS coordinates simulate drone movement  
✅ **Kafka Integration**: Events sent to Confluent Cloud  
✅ **Error Handling**: Graceful failures and retry logic  
✅ **Statistics**: Real-time tracking of sent/failed events  

## Verification Checklist

- [x] GCS Helper generates signed URLs for all 34 images
- [x] Event Generator creates events with UUIDs
- [x] Temperature logic works (normal vs hotspot)
- [x] wpi_12.png always triggers hotspot
- [x] Kafka Producer connects to Confluent Cloud
- [x] Events sent to `gridpulse.frames` topic
- [x] Unit tests pass
- [x] Connection test works
- [x] Full simulation runs successfully

## Next Steps

Ready for **Milestone 3: Flink Streaming Pipeline - Enrichment**

This will:
- Set up Flink SQL
- Read from `gridpulse.frames` topic
- Calculate `temp_delta = max_temp - ambient_temp`
- Write to `gridpulse.enriched` topic
- Preserve UUID for lineage tracking

## Troubleshooting

### GCS Authentication Error
```bash
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/wp-ai-key.json"
```

### Kafka Connection Error
Check `.env` file:
- `KAFKA_BOOTSTRAP_SERVERS`
- `KAFKA_API_KEY`
- `KAFKA_API_SECRET`

### No Events Appearing
1. Check Confluent Control Center
2. Verify topic name: `gridpulse.frames`
3. Run connection test: `./run_simulator.sh test`

## Files Created

```
simulator/
├── __init__.py
├── gcs_helper.py          # GCS signed URL generation
├── event_generator.py     # Event generation with UUID
├── kafka_producer.py      # Kafka producer for Confluent
└── drone_simulator.py     # Main orchestrator

config/
└── simulator_config.yaml  # Configuration

tests/
└── test_event_generator.py  # Unit tests

run_simulator.sh           # Easy run script
```

---

**Status**: ✅ MILESTONE 2 COMPLETE - Ready for Milestone 3!
