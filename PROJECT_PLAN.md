# GridPulse AI - Project Implementation Plan

## Overview
This document breaks down the GridPulse AI implementation into logical, bite-sized tasks and milestones. The project implements a real-time drone-based power line inspection system using Confluent Kafka, Apache Flink, Vertex AI/Gemini, and Google Cloud Platform.

**Target Timeline**: Demo-ready in <90 seconds runtime  
**Key Performance Target**: <2s latency end-to-end

---

## Milestone 1: Infrastructure & Environment Setup
**Goal**: Establish foundational cloud infrastructure and development environment

### Tasks:
1. **GCP Project Setup**
   - Create/verify GCP project with billing enabled
   - Enable required APIs: Vertex AI, BigQuery, Cloud Storage, Cloud Run
   - Create service account with appropriate permissions
   - Set up authentication credentials (JSON key)

2. **Confluent Cloud Setup**
   - Create Confluent Cloud account (Basic tier)
   - Create environment and cluster
   - Generate API keys for Kafka access
   - Document connection details (bootstrap servers, API key/secret)

3. **Kafka Topics Creation**
   - Create topic: `gridpulse.frames` (1 partition, JSON format)
   - Create topic: `gridpulse.enriched` (1 partition, JSON format)
   - Create topic: `gridpulse.anomalies` (1 partition, JSON format)
   - Verify topics in Confluent Control Center

4. **GCS Bucket Setup**
   - Create bucket: `wp-ai-bucket`
   - Create folder: `photos/thermal_images/`
   - Upload 34 test images (wpi_1.png to wpi_34.png)
   - Configure bucket permissions for signed URLs

5. **BigQuery Dataset Setup**
   - Create dataset: `gridpulse_ai`
   - Create table: `anomalies` (schema: event_id, drone_id, ts, lat, lon, defect_type, risk_score, explanation, action)
   - Create table: `lineage` (schema: event_id, ts, origin_topic, sink_topic, processing_stage)

6. **Development Environment**
   - Set up Python virtual environment
   - Install dependencies: kafka-python, google-cloud-storage, google-cloud-bigquery, google-cloud-aiplatform
   - Set up Node.js environment for UI (React)
   - Create `.env` file template for credentials

**Deliverables**: 
- Working GCP project with APIs enabled
- Confluent cluster with 3 topics created
- GCS bucket with 34 images uploaded
- BigQuery dataset with tables
- Local dev environment configured

**Estimated Time**: 2-3 hours

---

## Milestone 2: Data Simulator Development
**Goal**: Build Python simulator to generate realistic drone telemetry data

### Tasks:
1. **Core Simulator Module**
   - Create `simulator/drone_simulator.py`
   - Implement event generation with UUID (using `uuid` library)
   - Generate realistic lat/lon coordinates (simulate flight path)
   - Generate ambient_temp (20-30°C range)
   - Generate max_temp (with hotspot logic for wpi_12.png)
   - Map events to specific images (wpi_1.png to wpi_34.png)

2. **GCS Signed URL Generation**
   - Integrate GCS client library
   - Generate signed URLs with 1-hour expiration
   - Map image names to GCS paths (`gs://wp-ai-bucket/photos/thermal_images/wpi_X.png`)
   - Handle URL generation errors gracefully

3. **Hotspot Simulation Logic**
   - Force high `max_temp` (>50°C) for events using wpi_12.png
   - Random hotspot injection (10-15% of events) for other images
   - Ensure `temp_delta` >25°C for hotspot events

4. **Kafka Producer Integration**
   - Create `simulator/kafka_producer.py`
   - Connect to Confluent Kafka (using bootstrap servers + API keys)
   - Serialize events to JSON format
   - Send events to `gridpulse.frames` topic
   - Implement error handling and retry logic

5. **Simulator Configuration**
   - Create `config/simulator_config.yaml`
   - Configurable event rate (10-50 events/sec)
   - Configurable runtime (<90 seconds for demo)
   - Configurable hotspot probability
   - Command-line arguments for runtime control

6. **Testing & Validation**
   - Unit tests for UUID generation
   - Unit tests for temperature logic
   - Unit tests for signed URL generation
   - Integration test: send sample events to Kafka
   - Verify events in Confluent Control Center

**Deliverables**:
- Working Python simulator that generates events with UUIDs
- Events successfully published to `gridpulse.frames` topic
- Signed URLs generated for all 34 images
- Hotspot events properly flagged (especially wpi_12.png)

**Estimated Time**: 4-5 hours

---

## Milestone 3: Flink Streaming Pipeline - Enrichment
**Goal**: Set up Flink SQL for data enrichment (temp_delta calculation)

### Tasks:
1. **Flink Environment Setup**
   - Set up Flink cluster (Confluent Flink or local Flink)
   - Configure Kafka connector
   - Configure connection to Confluent Kafka
   - Test connectivity to Kafka topics

2. **Enrichment SQL Development**
   - Create Flink SQL script: `flink/enrichment.sql`
   - Read from `gridpulse.frames` topic
   - Calculate `temp_delta = max_temp - ambient_temp`
   - Preserve all original fields (event_id, drone_id, ts, lat, lon, etc.)
   - Write enriched events to `gridpulse.enriched` topic

3. **Data Validation**
   - Verify JSON schema compatibility
   - Test with sample events from simulator
   - Validate temp_delta calculations
   - Ensure UUID preservation through pipeline

4. **Error Handling**
   - Handle null/missing temperature values
   - Handle invalid JSON formats
   - Implement dead-letter queue for failed events
   - Add logging for debugging

5. **Performance Tuning**
   - Optimize for <2s latency
   - Configure checkpointing for fault tolerance
   - Test with 50 events/sec load

**Deliverables**:
- Flink SQL pipeline reading from `gridpulse.frames`
- Enriched events written to `gridpulse.enriched`
- temp_delta correctly calculated
- Performance meets <2s latency requirement

**Estimated Time**: 3-4 hours

---

## Milestone 4: AI Integration - Vertex AI/Gemini
**Goal**: Integrate Gemini 1.5 Flash for multimodal hotspot detection

### Tasks:
1. **Vertex AI Setup**
   - Enable Vertex AI API in GCP
   - Create/verify Gemini model endpoint (gemini-1.5-flash-001)
   - Set up service account with Vertex AI permissions
   - Test direct API call to Gemini (Python script)

2. **Flink Streaming Agents Configuration**
   - Research Flink ML_PREDICT function syntax
   - Configure Flink agent for Vertex AI integration
   - Set up authentication (service account JSON)
   - Test basic ML_PREDICT call

3. **Prompt Engineering**
   - Design prompt template for hotspot detection
   - Include: image_url, temp_delta, ambient_temp, max_temp
   - Request structured output: defect_type, risk_score, explanation, action
   - Test prompt with sample data (wpi_12.png)

4. **Flink SQL AI Pipeline**
   - Create Flink SQL script: `flink/ai_detection.sql`
   - Filter events where `temp_delta > 25` (threshold to reduce AI calls)
   - Call ML_PREDICT with Gemini model
   - Format prompt using CONCAT/CAST functions
   - Parse structured response (defect_type, risk_score, explanation, action)

5. **Fallback Strategy (if ML_PREDICT fails)**
   - Create HTTPS wrapper service (Cloud Run)
   - Implement Python service that calls Vertex AI API
   - Update Flink SQL to call HTTPS endpoint instead
   - Handle 404/model version errors gracefully

6. **Error Handling**
   - Handle model versioning issues (pin to gemini-1.5-flash-001)
   - Handle invalid image URLs (return defect_type "none")
   - Handle API rate limits
   - Implement retry logic with exponential backoff

7. **Testing**
   - Test with wpi_12.png (forced hotspot)
   - Test with normal images (low temp_delta)
   - Test with invalid URLs
   - Verify structured output format

**Deliverables**:
- Flink pipeline calling Vertex AI/Gemini
- Hotspot detection working for high temp_delta events
- Structured output (defect_type, risk_score, explanation, action)
- Error handling for edge cases

**Estimated Time**: 5-6 hours (may vary based on ML_PREDICT complexity)

---

## Milestone 5: Anomaly Output & Storage
**Goal**: Stream anomalies to Kafka and store in BigQuery

### Tasks:
1. **Anomaly Topic Writer**
   - Update Flink SQL to write to `gridpulse.anomalies` topic
   - Include all required fields: event_id, drone_id, ts, lat, lon, defect_type, risk_score, explanation, action
   - Ensure UUID preservation for lineage
   - Format as JSON

2. **BigQuery Sink Setup**
   - Configure Flink BigQuery connector (or separate consumer)
   - Create Python consumer: `consumers/bigquery_sink.py`
   - Read from `gridpulse.anomalies` topic
   - Write to BigQuery `anomalies` table
   - Handle schema mapping (JSON to BigQuery)

3. **Lineage Tracking**
   - Create `lineage` tracking logic
   - Record: event_id, ts, origin_topic, sink_topic, processing_stage
   - Write lineage records to BigQuery `lineage` table
   - Track flow: frames → enriched → anomalies

4. **Data Validation**
   - Verify anomalies appear in Kafka topic
   - Verify data in BigQuery tables
   - Query BigQuery to trace sample event (using event_id)
   - Validate lineage records

5. **Performance Optimization**
   - Batch writes to BigQuery (if using separate consumer)
   - Optimize for low latency
   - Handle BigQuery rate limits

**Deliverables**:
- Anomalies streaming to `gridpulse.anomalies` topic
- Data stored in BigQuery `anomalies` table
- Lineage tracking working in BigQuery `lineage` table
- Can query and trace events by UUID

**Estimated Time**: 3-4 hours

---

## Milestone 6: Real-Time UI Dashboard
**Goal**: Build React dashboard with real-time updates, map visualization, and event feed

### Tasks:
1. **React Project Setup**
   - Initialize React app (Create React App or Vite)
   - Install dependencies: kafkajs, react-leaflet (or Google Maps), socket.io-client (if needed)
   - Set up project structure

2. **Kafka Consumer Integration**
   - Create `ui/src/services/kafkaConsumer.js`
   - Connect to Confluent Kafka using kafkajs
   - Subscribe to `gridpulse.anomalies` topic
   - Subscribe to `gridpulse.frames` topic (for drone path)
   - Handle reconnection and errors

3. **Map Component Development**
   - Create `ui/src/components/MapView.jsx`
   - Integrate map library (Leaflet or Google Maps)
   - Display drone path (animated blue line/marker based on lat/lon sequence)
   - Display event pins:
     - Green pins: normal events (risk_score < 50)
     - Yellow pins: warnings (risk_score 50-80)
     - Red pins: hotspots (risk_score > 80)
   - Animate pins appearing on map
   - Animate drone "flying" along path

4. **Event Feed Component**
   - Create `ui/src/components/EventFeed.jsx`
   - Left sidebar/feed showing raw event JSON
   - Scrollable log of events from `gridpulse.frames`
   - Sync with map (highlight event when clicked)
   - Color-code events (green/yellow/red)
   - Show event details: event_id, ts, lat/lon, temperatures, defect_type, risk_score

5. **Real-Time Updates**
   - Implement WebSocket or polling for real-time updates
   - Update map pins as events arrive
   - Update event feed as events arrive
   - Add subtle animations/sounds for new events (optional)
   - Handle high event rates (throttle/debounce if needed)

6. **Dashboard Layout**
   - Create `ui/src/components/Dashboard.jsx`
   - Layout: Map on right (70%), Event Feed on left (30%)
   - Header with title "GridPulse AI"
   - Stats panel: total events, hotspots detected, avg latency
   - Responsive design

7. **Styling & UX**
   - Modern, clean UI design
   - Color scheme: green/yellow/red for risk levels
   - Smooth animations for map updates
   - Loading states
   - Error handling UI

8. **Testing**
   - Test with simulator running
   - Verify events pop up in real-time
   - Verify drone path animation
   - Verify red pins for hotspots
   - Test with high event rates

**Deliverables**:
- React dashboard displaying real-time events
- Animated map with drone path and colored pins
- Event feed sidebar synced with map
- Visual "wow" factor with animations

**Estimated Time**: 6-8 hours

---

## Milestone 7: End-to-End Integration & Testing
**Goal**: Integrate all components and validate end-to-end flow

### Tasks:
1. **Integration Testing**
   - Run full pipeline: Simulator → Kafka → Flink → AI → Anomalies → UI
   - Verify <2s latency (ingest to alert)
   - Verify UUID preservation through entire pipeline
   - Verify lineage tracking in BigQuery

2. **Functional Testing**
   - Test normal flow: Low temp_delta → no AI call → green pins
   - Test hotspot flow: High temp_delta (wpi_12.png) → AI detects → red pin
   - Test edge cases: Invalid URLs → graceful failure
   - Test empty state: No events → empty UI

3. **Performance Testing**
   - Run simulator at 50 events/sec
   - Measure latency at each stage
   - Verify UI handles high event rates
   - Check Flink checkpointing

4. **Lineage Validation**
   - Query BigQuery with sample event_id
   - Trace event from `frames` → `enriched` → `anomalies`
   - Verify timestamps and processing stages
   - Create manual lineage diagram

5. **Demo Script Preparation**
   - Create demo script (<90 seconds)
   - Identify "wow" moments (hotspot detection, red pins)
   - Prepare talking points for ROI demonstration
   - Test demo flow multiple times

6. **Documentation**
   - Update README with setup instructions
   - Document architecture decisions
   - Document data flow diagram
   - Document troubleshooting guide

**Deliverables**:
- Fully integrated system working end-to-end
- Performance meets <2s latency requirement
- Demo script ready (<90 seconds)
- Documentation complete

**Estimated Time**: 4-5 hours

---

## Milestone 8: Demo Preparation & Polish
**Goal**: Finalize demo, add polish, and prepare presentation materials

### Tasks:
1. **Demo Optimization**
   - Fine-tune simulator timing (<90 seconds runtime)
   - Ensure hotspot appears early (wpi_12.png)
   - Optimize UI animations for smooth demo
   - Test demo flow multiple times

2. **ROI Demonstration Prep**
   - Prepare metrics: cost reduction (20-30%), outage prevention
   - Create example: "Caught hotspot early, avoiding $500K downtime"
   - Add ROI indicators to UI (optional)

3. **Visual Polish**
   - Finalize UI styling
   - Ensure color-coding is clear
   - Add loading indicators
   - Polish animations

4. **Error Handling & Resilience**
   - Test failure scenarios
   - Ensure graceful degradation
   - Add user-friendly error messages

5. **Presentation Materials**
   - Create architecture diagram
   - Create data flow diagram
   - Prepare slides (if needed)
   - Record demo video (optional)

6. **Final Testing**
   - Run complete demo 5+ times
   - Verify consistency
   - Fix any last-minute bugs
   - Prepare backup plan (if something fails)

**Deliverables**:
- Polished demo ready for presentation
- Demo runs consistently in <90 seconds
- Presentation materials prepared
- System is stable and reliable

**Estimated Time**: 3-4 hours

---

## Summary Timeline

| Milestone | Estimated Time | Dependencies |
|-----------|---------------|--------------|
| 1. Infrastructure Setup | 2-3 hours | None |
| 2. Data Simulator | 4-5 hours | Milestone 1 |
| 3. Flink Enrichment | 3-4 hours | Milestones 1, 2 |
| 4. AI Integration | 5-6 hours | Milestone 3 |
| 5. Anomaly Output & Storage | 3-4 hours | Milestone 4 |
| 6. UI Dashboard | 6-8 hours | Milestone 5 |
| 7. E2E Integration | 4-5 hours | Milestone 6 |
| 8. Demo Prep & Polish | 3-4 hours | Milestone 7 |

**Total Estimated Time**: 30-39 hours

---

## Risk Mitigation

### High-Risk Areas:
1. **Flink ML_PREDICT Integration**: May have compatibility issues
   - **Mitigation**: Have HTTPS wrapper (Cloud Run) ready as fallback

2. **Gemini Model Versioning**: Model versions may change or have 404 errors
   - **Mitigation**: Pin to specific version (gemini-1.5-flash-001), handle errors gracefully

3. **Latency Requirements**: <2s end-to-end may be challenging
   - **Mitigation**: Optimize at each stage, use threshold (temp_delta >25) to reduce AI calls

4. **UI Real-Time Performance**: High event rates may cause UI lag
   - **Mitigation**: Implement throttling/debouncing, optimize React rendering

### Medium-Risk Areas:
1. **Signed URL Generation**: May have expiration issues
   - **Mitigation**: Generate URLs with 1-hour expiration, refresh if needed

2. **BigQuery Rate Limits**: May hit quota limits
   - **Mitigation**: Batch writes, use streaming inserts efficiently

---

## Success Criteria

- ✅ Simulator generates events with UUIDs and publishes to Kafka
- ✅ Flink enriches data and calculates temp_delta
- ✅ AI detects hotspots for high temp_delta events (especially wpi_12.png)
- ✅ Anomalies stream to Kafka and store in BigQuery
- ✅ UI displays real-time events with animated map and event feed
- ✅ End-to-end latency <2s
- ✅ Demo runs in <90 seconds
- ✅ Lineage tracking works (can trace events by UUID)
- ✅ System handles edge cases gracefully

---

## Next Steps

1. Review this plan with stakeholders
2. Set up development environment (Milestone 1)
3. Begin implementation following milestones sequentially
4. Update plan as needed based on discoveries during implementation
