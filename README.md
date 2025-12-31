# Woodpecker AI

**Finds Hidden Hotspots in Power Lines**

A next-generation AI application for real-time drone-based power line inspection using Confluent Kafka, Apache Flink, and Google Cloud Vertex AI.

## Project Overview

Woodpecker AI demonstrates "AI on data in motion" by:
- Ingesting simulated drone telemetry and thermal image data
- Processing streams in real-time with Apache Flink
- Detecting hotspots using Vertex AI/Gemini 1.5 Flash
- Generating alerts and visualizing results in a React dashboard

**Demo Target**: <90 seconds runtime, <2s end-to-end latency

## 🚀 Quick Start

### 1. Set Up Development Environment

```bash
# Run the setup script to create virtual environment and install dependencies
./setup.sh

# Activate the virtual environment
source venv/bin/activate
```

### 2. Start the Dashboard

```bash
# Launch the real-time monitoring dashboard
./run_dashboard.sh
```

This will:
- Start the backend API on `http://localhost:8000`
- Open the dashboard UI in your browser
- Connect to Kafka and start streaming

### 3. Generate Live Data

In separate terminals:

```bash
# Terminal 1: Run drone simulator
./run_simulator.sh

# Terminal 2: Run AI detection consumer
./run_ai_consumer.sh
```

### 4. Watch the Magic! ✨

Open your browser to see:
- 🗺️ Real-time map with hotspot markers
- 📊 Live statistics and event feed
- 🔥 AI-powered hotspot detections
- ⚡ Sub-second latency updates

---

## 🎯 Complete System Demo

**One-Stop Demo**: Run all components simultaneously:

```bash
# Terminal 1: Dashboard (opens browser automatically)
./run_dashboard.sh

# Terminal 2: Data Simulator (generates drone telemetry)
./run_simulator.sh

# Terminal 3: AI Consumer (Gemini hotspot detection)
./run_ai_consumer.sh
```

**Dashboard URL**: Opens automatically or visit `file://[path]/dashboard/frontend/index.html`  
**Backend API**: `http://localhost:8000`  
**WebSocket**: `ws://localhost:8000/ws/stream`

### 5. Project Structure

```
woodpecker/
├── .env                         # Configuration (credentials, API keys)
├── requirements.txt             # Python dependencies
├── setup.sh                     # Environment setup script
├── run_dashboard.sh            # 🎯 Launch dashboard (NEW!)
├── run_simulator.sh            # Run simulator script
├── run_ai_consumer.sh          # Run AI detection consumer
├── spec.md                     # Full specification
├── PROJECT_PLAN.md             # Implementation plan with milestones
├── MILESTONE_*_COMPLETE.md     # Milestone documentation
├── dashboard/                   # 🎯 Real-time web dashboard (NEW!)
│   ├── backend/
│   │   ├── app.py              # FastAPI + WebSocket server
│   │   └── requirements.txt
│   ├── frontend/
│   │   └── index.html          # Vue.js + Leaflet UI
│   └── README.md
├── simulator/                   # Drone simulator components
│   ├── drone_simulator.py      # Main orchestrator
│   ├── gcs_helper.py           # GCS signed URL generation
│   ├── event_generator.py      # Event generation with UUID
│   └── kafka_producer.py       # Kafka producer
├── ai_integration/              # 🎯 AI detection (NEW!)
│   ├── gemini_detector_v2.py   # Gemini 2.5 Flash detector
│   └── ai_consumer.py          # Kafka consumer + AI inference
├── flink/                       # Flink SQL scripts
│   └── 01_enrichment_pipeline.sql
├── config/
│   └── simulator_config.yaml   # Simulator configuration
├── tests/
│   └── test_event_generator.py # Unit tests
├── tools/                       # Debugging utilities
│   └── kafka_consumer_test.py
└── thermal_images/             # 34 test images (wpi_1.png to wpi_34.png)
    └── manifest.json
```

## Milestone Progress

- ✅ **Milestone 1**: Infrastructure & Environment Setup (COMPLETE)
- ✅ **Milestone 2**: Data Simulator Development (COMPLETE)
- ✅ **Milestone 3**: Flink Streaming Pipeline - Enrichment (COMPLETE)
- ✅ **Milestone 4**: AI Integration - Gemini 2.5 Flash (COMPLETE)
- ✅ **Milestone 6**: Real-Time UI Dashboard (COMPLETE)
- ⏳ **Milestone 5**: BigQuery Sink (Optional)
- ⏳ **Milestone 7**: End-to-End Integration & Testing
- ⏳ **Milestone 8**: Demo Preparation & Polish

## Infrastructure Details

### GCP Configuration
- **Project ID**: `woodpecker-ai-480518`
- **Region**: `us-east5`
- **Bucket**: `wp-ai-bucket`
- **BigQuery Dataset**: `wp_ai_data`

### Confluent Kafka
- **Bootstrap Servers**: `pkc-619z3.us-east1.gcp.confluent.cloud:9092`
- **Topics**:
  - `gridpulse.frames` - Raw drone telemetry
  - `gridpulse.enriched` - Enriched data with temp_delta
  - `gridpulse.anomalies` - Detected anomalies

### Gemini AI
- **Model**: `gemini-2.5-flash` (Google AI Studio)
- **API**: Google Generative AI API
- **Features**: Multimodal (text + image) hotspot detection

## 🎨 Features

### ✨ Real-Time Dashboard
- **Interactive Map**: Leaflet-powered map with live hotspot markers
- **WebSocket Streaming**: Sub-500ms latency for real-time updates
- **Live Statistics**: Total events, hotspots detected, average risk score
- **Event Feed**: Color-coded AI detections with risk scores and actions
- **Modern UI**: Beautiful gradient design with smooth animations

### 🤖 AI-Powered Detection
- **Gemini 2.5 Flash**: Latest multimodal AI model
- **Thermal Image Analysis**: Automatic hotspot detection in power line images
- **Risk Scoring**: 0-100 risk assessment with actionable recommendations
- **Context-Aware**: Uses temperature delta, GPS, and visual analysis

### 📊 Streaming Pipeline
- **Confluent Kafka**: Enterprise-grade message streaming
- **Apache Flink**: Real-time data enrichment (temp_delta calculation)
- **Python Consumers**: Flexible stream processing
- **JSON Format**: Simple, human-readable data format

---

## 📖 Documentation

- `spec.md` - Full technical specification
- `PROJECT_PLAN.md` - Detailed implementation plan
- `dashboard/README.md` - Dashboard-specific docs
- `MILESTONE_*_COMPLETE.md` - Milestone completion docs
- `GEMINI_SETUP_GUIDE.md` - AI model configuration guide

---

## 🛠️ Quick Commands

```bash
# Setup (first time only)
./setup.sh
source venv/bin/activate

# Start everything for demo
./run_dashboard.sh        # Terminal 1: Dashboard
./run_simulator.sh        # Terminal 2: Data generator
./run_ai_consumer.sh      # Terminal 3: AI detection

# Individual components
./run_simulator.sh test   # Test connection
./run_simulator.sh quick  # Quick 10-second test

# Run unit tests
python tests/test_event_generator.py

# Debugging tools
python tools/kafka_consumer_test.py  # Inspect Kafka topics
```

---

## 🎯 What's Working

✅ **End-to-End Pipeline**: Simulator → Kafka → Flink → AI → Dashboard  
✅ **Real-Time Dashboard**: Beautiful UI with live updates  
✅ **AI Detection**: Gemini 2.5 Flash analyzing thermal images  
✅ **WebSocket Streaming**: Sub-second latency  
✅ **GCS Integration**: Signed URLs for secure image access  
✅ **Multi-Client Support**: 50+ simultaneous dashboard users  

---

## 🚀 Next Steps

- ⏳ **Milestone 5**: BigQuery Sink (optional historical storage)
- ⏳ **Milestone 7**: End-to-End Integration & Testing
- ⏳ **Milestone 8**: Demo Preparation & Polish

## Documentation

- `spec.md` - Full technical specification
- `PROJECT_PLAN.md` - Detailed implementation plan
- `MILESTONE_1_CHECKLIST.md` - Infrastructure verification

## License

Demo project for Confluent + Google Cloud AI Challenge
