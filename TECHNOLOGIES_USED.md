# Technologies Used - Woodpecker AI

## 📋 Complete Technology Stack

### Programming Languages
- **Python 3.14** - Backend services, AI consumer, simulator, utilities
- **JavaScript (ES6+)** - Frontend application logic
- **SQL** - Apache Flink stream processing queries
- **Bash** - Shell scripts for automation
- **HTML5** - Frontend structure
- **CSS3** - Frontend styling and animations

---

### Frameworks & Libraries

#### Backend Frameworks
- **FastAPI** - High-performance Python web framework for REST API and WebSocket server
- **Uvicorn** - ASGI server for FastAPI application

#### Frontend Frameworks
- **Vue.js 3** - Progressive JavaScript framework for UI
- **Leaflet.js** - Open-source interactive mapping library

#### Data Processing
- **Apache Flink SQL** - Stream processing and data enrichment

---

### Cloud Platforms
- **Google Cloud Platform (GCP)** - Primary cloud infrastructure
- **Confluent Cloud** - Managed Apache Kafka service

---

### Cloud Services

#### Google Cloud Services
- **Google Cloud Storage (GCS)** - Object storage for thermal images
- **Google Gemini 2.5 Flash** - Multimodal AI for hotspot detection (via AI Studio API)
- **Google Generative AI API** - API for Gemini model access

#### Confluent Services
- **Confluent Kafka Cloud** - Managed Apache Kafka for real-time streaming
- **Confluent Flink (Cloud)** - Managed Apache Flink for stream processing

---

### Databases & Storage

#### Streaming Data
- **Apache Kafka** - Distributed event streaming platform
  - Topics: `gridpulse.frames`, `gridpulse.enriched`, `gridpulse.anomalies`
  - Consumer groups: `dashboard-frames-consumer`, `dashboard-anomalies-consumer`, `ai-detection-consumer`

#### Object Storage
- **Google Cloud Storage** - Thermal image storage with signed URL access
  - Bucket: `wp-ai-bucket`
  - 34 thermal images (PNG format)

#### In-Memory Storage
- **Python dictionaries** - Historical events cache (last 100 events/anomalies)

---

### APIs & SDKs

#### AI/ML APIs
- **Google Generative AI API** - Gemini 2.5 Flash model access
- **Google Cloud Storage API** - Object storage and signed URL generation

#### Streaming APIs
- **Confluent Kafka REST API** - Topic management and administration
- **Kafka Admin API** - Programmatic topic creation/deletion

#### Python SDKs
- **google-generativeai** - Google AI Studio SDK for Gemini
- **google-cloud-storage** - GCS Python client
- **confluent-kafka** - Python Kafka client library

---

### Development Tools & Libraries

#### Python Libraries
- **confluent-kafka** - Apache Kafka client for Python
- **fastapi** - Web framework for APIs
- **uvicorn** - ASGI server
- **python-dotenv** - Environment variable management
- **requests** - HTTP library for API calls
- **pyyaml** - YAML configuration parsing
- **google-cloud-storage** - GCS client
- **google-generativeai** - Gemini AI client

#### JavaScript Libraries
- **Vue.js 3** (CDN) - Frontend framework
- **Leaflet.js** - Interactive maps
- **WebSocket API** - Real-time bi-directional communication

---

### Infrastructure & DevOps

#### Authentication & Security
- **SASL_SSL** - Kafka authentication protocol
- **GCS Signed URLs** - Secure, temporary object access
- **Google Cloud Service Account** - GCP authentication
- **API Keys** - Gemini AI authentication

#### Configuration Management
- **.env files** - Environment variable configuration
- **YAML** - Simulator configuration files
- **JSON** - Thermal image manifests

---

### Stream Processing Architecture

#### Apache Kafka Topics
1. **gridpulse.frames** (JSON)
   - Raw drone telemetry and thermal data
   - 1 partition, replication factor 3
   - 1-hour retention (demo), configurable

2. **gridpulse.enriched** (Avro)
   - Flink-processed enriched events
   - Temperature delta calculations
   - Schema registry integration

3. **gridpulse.anomalies** (JSON)
   - AI-detected hotspots only
   - Risk scores, classifications, explanations
   - 1-hour retention

#### Consumer Groups
- `dashboard-frames-consumer` - UI drone movement
- `dashboard-anomalies-consumer` - UI AI results
- `ai-detection-consumer-v2` - AI processing pipeline

---

### Data Formats & Protocols

#### Data Formats
- **JSON** - Primary message format (frames, anomalies)
- **Avro** - Flink output format (enriched)
- **PNG** - Thermal image format
- **YAML** - Configuration files

#### Network Protocols
- **SASL_SSL** - Kafka authentication and encryption
- **HTTPS** - GCS signed URLs, API calls
- **WebSocket (ws://)** - Real-time UI updates
- **HTTP/REST** - API endpoints

---

### Frontend Technologies

#### UI Components
- **Vue.js 3 Composition API** - Reactive UI state
- **Leaflet.js** - Interactive map with markers, trails, popups
- **WebSocket Client API** - Real-time event streaming
- **Fetch API** - HTTP requests for historical data

#### CSS Features
- **CSS Grid** - Layout system
- **CSS Flexbox** - Component layouts
- **CSS Animations** - Drone movement, pin drops
- **CSS Gradients** - Visual styling
- **CSS Transforms** - Element animations

#### Map Features
- **OpenStreetMap Tiles** - Base map layer
- **Custom Markers** - Drone icon (🚁), hotspot pins (🔴/🟢)
- **Polylines** - Drone flight trail
- **Popups** - Event details and AI reasoning

---

### Backend Architecture

#### FastAPI Application
- **REST Endpoints:**
  - `GET /` - Health check
  - `GET /api/stats` - Current statistics
  - `GET /api/events` - Historical events (for browser refresh)

- **WebSocket Endpoints:**
  - `WS /ws/stream` - Real-time event streaming

#### Kafka Consumers (Backend)
- **Frames Consumer** - Reads `gridpulse.frames` for drone movement
- **Anomalies Consumer** - Reads `gridpulse.anomalies` for AI results
- **Parallel Polling** - Both consumers in single event loop

---

### AI/ML Stack

#### Model
- **Google Gemini 2.5 Flash** - Multimodal AI (text + image)
- **Vision Capabilities** - Thermal image analysis
- **Structured Output** - JSON response format

#### Prompt Engineering
- **Visual Analysis Emphasis** - "Look at the IMAGE, not just numbers"
- **Hotspot Criteria** - Bright spots, concentrated heat, visual anomalies
- **Risk Scoring** - 0-100 scale with explanations
- **Actionable Recommendations** - Immediate actions for operators

#### Image Processing
- **GCS Signed URLs** - Secure, expiring image access (1-hour validity)
- **Image Download** - Local temp files for Gemini File API
- **File Upload** - Gemini File API for image analysis
- **Automatic Cleanup** - Temp file deletion after processing

---

### Automation & Scripts

#### Shell Scripts
- **run_dashboard.sh** - Launch dashboard (backend + frontend)
- **run_simulator.sh** - Execute drone simulator
- **run_ai_consumer.sh** - Start AI detection pipeline
- **cleanup_demo.sh** - Reset demo environment
- **setup.sh** - Initialize Python environment

#### Python Utilities
- **cleanup_demo.py** - Smart Kafka retention management
- **drone_simulator.py** - Event generation
- **gcs_helper.py** - GCS operations and signed URLs
- **event_generator.py** - Telemetry data generation
- **kafka_consumer_test.py** - Debug Kafka topics
- **trace_event.py** - Event lineage tracking

---

### Development Environment

#### Python Environment
- **venv** - Virtual environment isolation
- **pip** - Package management
- **requirements.txt** - Dependency specification

#### Browser Support
- **Chrome/Chromium** - Primary testing browser
- **Safari** - macOS compatibility
- **Firefox** - Cross-browser testing

---

### Monitoring & Observability

#### Logging
- **Python logging** - Backend application logs
- **Console output** - Real-time event processing logs
- **Kafka message logs** - Event delivery confirmations

#### Debugging Tools
- **kafka_consumer_test.py** - Inspect topic contents
- **trace_event.py** - Event lineage through topics
- **Debug endpoints** - `/api/stats`, `/api/events`

#### Statistics Tracking
- **Total Events** - All drone positions processed
- **Hotspots Detected** - AI-confirmed anomalies
- **Average Risk Score** - Rolling average across detections
- **Last Updated** - ISO 8601 timestamps

---

### Version Control & Collaboration
- **Git** - Source control
- **GitHub** - Code hosting
- **Markdown** - Documentation format

---

## 📊 Technology Categories Summary

| Category | Count | Key Technologies |
|----------|-------|-----------------|
| **Programming Languages** | 6 | Python, JavaScript, SQL, Bash, HTML, CSS |
| **Frameworks** | 4 | FastAPI, Vue.js, Flink SQL, Uvicorn |
| **Cloud Platforms** | 2 | Google Cloud, Confluent Cloud |
| **Cloud Services** | 5 | GCS, Gemini AI, Kafka Cloud, Flink Cloud |
| **APIs** | 6 | Gemini API, GCS API, Kafka API, Admin API |
| **Libraries** | 15+ | confluent-kafka, google-generativeai, leaflet, etc. |

---

## 🏗️ Architecture Stack Summary

```
┌─────────────────────────────────────────────────────────────┐
│                     PRESENTATION LAYER                      │
│  Vue.js 3 + Leaflet.js + WebSockets + HTML5/CSS3          │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────┐
│                     APPLICATION LAYER                       │
│  FastAPI + Uvicorn + Python 3.14 + WebSocket Server       │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────┐
│                    STREAMING DATA LAYER                     │
│  Apache Kafka (Confluent Cloud) + Flink SQL               │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────┐
│                      AI/ML LAYER                            │
│  Google Gemini 2.5 Flash + Generative AI API              │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────┐
│                     STORAGE LAYER                           │
│  Google Cloud Storage + Kafka Topics (event store)        │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎯 Key Technology Decisions

### Why Apache Kafka?
- **Real-time streaming** - Sub-second latency for events
- **Durability** - Events persisted for replay/debugging
- **Scalability** - Handles high throughput (1000+ events/sec)
- **Decoupling** - Producer/consumer independence

### Why Google Gemini?
- **Multimodal** - Analyzes both text (temp data) and images (thermal)
- **Fast** - 2-5 second inference per image
- **Accurate** - Strong visual reasoning for anomaly detection
- **API Simplicity** - Easy integration via google-generativeai SDK

### Why FastAPI?
- **Performance** - High throughput with async/await
- **WebSockets** - Native support for real-time streaming
- **Type Safety** - Pydantic models for data validation
- **Auto Docs** - OpenAPI/Swagger built-in

### Why Vue.js?
- **Reactive** - Automatic UI updates on data changes
- **Lightweight** - CDN-based, no build step needed
- **Composition API** - Clean, maintainable code
- **Easy Integration** - Works with Leaflet.js seamlessly

### Why Confluent Cloud?
- **Fully Managed** - No Kafka cluster management
- **Global** - Multi-region deployment
- **Flink Integration** - Native stream processing
- **Schema Registry** - Built-in data governance

---

## 🔗 Technology Links

### Documentation
- [Apache Kafka](https://kafka.apache.org/documentation/)
- [Confluent Cloud](https://docs.confluent.io/cloud/current/overview.html)
- [Google Gemini](https://ai.google.dev/gemini-api/docs)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Vue.js 3](https://vuejs.org/)
- [Leaflet.js](https://leafletjs.com/)
- [Apache Flink](https://flink.apache.org/)

### APIs
- [Google Generative AI](https://ai.google.dev/gemini-api/docs/quickstart)
- [Google Cloud Storage](https://cloud.google.com/storage/docs/apis)
- [Confluent Kafka Python](https://docs.confluent.io/kafka-clients/python/current/overview.html)

---

**Total Unique Technologies Used: 50+**

*Building production-grade AI systems on streaming data.* 🚀🪶
