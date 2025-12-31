# GridPulse AI Specification

## Introduction
GridPulse AI is a next-generation AI application designed for real-time drone-based power line inspection. It integrates Confluent for streaming data processing and Google Cloud for AI and storage, with a focus on "AI on data in motion" for hotspot detection. The project is tailored for the Confluent + Google Cloud AI Challenge, demonstrating how real-time data streams from drones can unlock predictive maintenance to prevent power outages.

The system ingests drone telemetry and thermal image metadata, enriches the data in streams, uses AI to detect anomalies (e.g., hotspots), and generates alerts. It prioritizes simplicity for a demo, using JSON formats (skipping Avro for ease), minimal attributes, and URLs for images to avoid complexity. Each event will have a unique UUID for identification and lineage tracking. Use 34 specific pre-uploaded images (wpi_1.png to wpi_34.png) from gs://wp-ai-bucket/photos/thermal_images/, with wpi_12.png as the designated hotspot image for testing.

**Date Compiled**: December 22, 2025  
**Version**: 1.2 (Demo Prototype - Updated with UUID, UI Details, Specific Images, and Compiled Requirements)  
**Goals**: Build a scalable, low-latency (<2s end-to-end) demo that runs in <90 seconds, showcasing ROI (20–30% cost reduction in inspections via AI-driven alerts). No live drone required—use simulator.

## Requirements

### Functional Requirements
- **Data Ingest**: Simulate or ingest drone data including telemetry (location, temperatures) and thermal image metadata (URLs from GCS). Use a Python simulator for demo data generation, with random hotspots for testing. Incorporate 34 specific images (wpi_1.png to wpi_34.png) from gs://wp-ai-bucket/photos/thermal_images/; force high max_temp for wpi_12.png to simulate hotspot triggering.
- **Streaming Processing**: Use Confluent Kafka for data in motion (JSON topics); Flink for enrichment (e.g., calculate temp_delta) and AI calls. Use Flink Streaming Agents for native integration; fallback to HTTPS wrapper (e.g., Cloud Run) if direct ML_PREDICT issues (e.g., use CONCAT/CAST for payload if FORMAT unsupported).
- **AI Detection**: Invoke Vertex AI/Gemini 1.5 Flash for multimodal hotspot detection (prompt with image URL + temp_delta). Detect issues like hotspots (temp_delta >25°C), with structured output (defect_type, risk_score, explanation, action). Handle model versioning (e.g., gemini-1.5-flash-001) and errors like 404 by pinning versions or recreating models.
- **Alerts & Output**: Stream anomalies to Kafka topic; display in UI (map pins, tables); store results in BigQuery for auditing. Include SMS/email mocks for high-risk alerts.
- **Demo Flow**: End-to-end: Simulate data → Kafka ingest → Flink enrichment/AI → alerts in UI. Trigger "hotspots" randomly for "wow" moments, with forced high temp_delta for wpi_12.png.
- **ROI Demonstration**: Highlight how real-time AI prevents outages (e.g., "Caught hotspot early, avoiding $500K downtime").
- **Unique Event ID**: Each event across all models/topics must include a unique UUID (e.g., "event_id") for traceability and lineage, generated at ingest (use Python uuid lib in simulator).
- **Data Lineage**: Track event flow from origin to sink (e.g., via ts and UUID); provide diagram and manual tracking for demo; design for tools like GCP Data Catalog in production.
- **UI-Specific**: Real-time dashboard showing events popping up as simulator runs; map with animated "flying" drone (blue path/marker based on lat/lon sequence); red pins/markers for hotspots (risk >80); left sidebar/feed for raw event details (e.g., scrollable log of JSON from gridpulse.frames, synced with map). Use color-coding (green normal, yellow warning, red critical); subtle animations/sounds for pops.

### Non-Functional Requirements
- **Performance**: <2s latency from ingest to alert; handle 10-50 events/sec (demo scale).
- **Scalability**: 1 partition per topic (demo); design for multi-drone fleets (scale partitions/CFU in production).
- **Reliability**: Fault-tolerant (Flink checkpoints, Kafka retries); handle invalid URLs/temp data gracefully (e.g., defect_type "none" if fetch fails).
- **Security**: Use signed GCS URLs (expire 1h, generated in simulator); API keys for Confluent; service accounts for Vertex AI.
- **Cost**: Free tiers for demo (<$0.10/run); optimize AI calls (threshold on temp_delta >25 to avoid unnecessary inferences).
- **Simplicity**: JSON formats only (no Avro/Schema Registry); minimal attributes (focus on core: ts, lat/lon, ambient_temp, max_temp, image_url, event_id UUID); no binary images—URLs only (Gemini fetches directly, no manual downloads in code/Flink—server-side, <100ms in same region).
- **Compliance**: Traceable lineage (ts + UUID as keys for origin tracking); audit logs in BigQuery.
- **Demo-Specific**: <90 seconds runtime; visual "wow" in UI (events popping, drone flying animation, red hotspots); use 34 specific images for testing, with local copies for dev.

### Assumptions & Constraints
- Free Confluent Basic + GCP tiers.
- No live drone—use Python simulator.
- Current date: December 22, 2025—use latest APIs (e.g., Gemini 1.5 Flash).
- Demo runtime: <90 seconds; no production deployment.
- Skip Pub/Sub unless edge reliability needed—direct Kafka producer for simplicity.
- No binary images; URLs only to avoid complexity (Gemini handles fetch seamlessly).
- 34 pre-uploaded images in GCS (wpi_1.png to wpi_34.png), with local copies; wpi_12.png for hotspot testing.

## Architecture Decisions

### High-Level Architecture
- **Ingress/Storage**: Drone/simulator uploads images to GCS (get signed URL); sends JSON metadata to Kafka. (Decision: GCS for images to avoid Kafka bloat; signed URLs for security/simplicity—Gemini fetches directly, no manual downloads in code/Flink.)
- **Streaming**: Confluent Kafka as bus (JSON topics); Flink for processing (enrichment joins, agent calls). (Decision: JSON over Avro for demo simplicity; 1 partition for low volume.)
- **AI Integration**: Flink Streaming Agents invoke Vertex AI/Gemini via ML_PREDICT (prompt with URL + data). (Decision: Agents for native "AI on data in motion"; fallback to HTTPS wrapper if direct call issues; use CONCAT/CAST for payload if FORMAT unsupported.)
- **Output**: Anomalies to Kafka topic; UI consumer for alerts; BigQuery sink for storage. (Decision: React on GKE for visual demo; deploy for scalability.)
- **Lineage**: ts + UUID as unique keys for tracing (origin → enrichment → AI → sink). (Decision: Manual diagram for demo; design for GCP Data Catalog in prod.)

### Key Decisions & Rationale
- **JSON vs. Avro**: Skip Avro for simplicity (easier debugging, no Registry setup). Rationale: Demo-focused; JSON sufficient for small scale.
- **Minimal Attributes**: Trim to essentials (ts, lat/lon, ambient_temp, max_temp, image_url, event_id UUID). Rationale: Reduces complexity/payload; focus on hotspot logic (temp_delta derived in Flink).
- **URLs for Images**: No binary—GCS signed URLs only. Rationale: Avoids bloat (5-15MB images); Gemini fetches seamlessly (no manual downloads in Flink/code—server-side, <100ms in same region); signed for security without complexity.
- **Flink Agents**: Native for AI calls. Rationale: Integrated/low-latency; challenge-aligned. Use ML_PREDICT for Gemini; CONCAT/CAST for payload.
- **Simulator**: Python for data generation. Rationale: No live drone; random hotspots for testing; force high max_temp for wpi_12.png to trigger AI.
- **UI**: React with kafkajs consumer. Rationale: Visual "wow" (events popping up, animated flying drone on map, red hotspots, left sidebar for synced event details); deploy on GKE.
- **No Pub/Sub**: Skip for simplicity. Rationale: Direct Kafka producer sufficient for demo.
- **Testing Focus**: E2E with injected anomalies. Rationale: Ensure <2s latency; cover edges like invalid URLs.
- **UUID Addition**: Every event includes unique UUID (generated at ingest). Rationale: Enhances lineage without complexity (use Python uuid lib in simulator).
- **Specific Images**: Use 34 pre-uploaded wpi_*.png; local copies for dev. Rationale: Real testing data; wpi_12.png for hotspot simulation.

### Data Flow Diagram (Text)
```
Drone/Simulator → GCS Image Upload (signed URL) → JSON Metadata (with UUID) to Kafka (gridpulse.frames)
  ↓
Kafka Stream → Flink (enrich temp_delta = max_temp - ambient_temp → gridpulse.enriched)
  ↓ (If temp_delta >25)
Flink Agent → Vertex AI/Gemini Call (prompt with URL + data → detect hotspot)
  ↓
Anomaly JSON (with UUID) to Kafka (gridpulse.anomalies) → UI Alerts (pop-ups, map with flying drone/red pins, left sidebar for event details) + BigQuery Sink (for storage/lineage)
```

## Data Models

### Ingress Model: gridpulse.frames (JSON)
```json
// Example Event (Minimal + UUID)
{
  "event_id": "string",  // Unique UUID, e.g., "123e4567-e89b-12d3-a456-426614174000"
  "drone_id": "string",  // e.g., "GRID-001"
  "ts": "long",  // e.g., 1735689231000
  "lat": "double",  // e.g., 40.7580
  "lon": "double",  // e.g., -73.9855
  "ambient_temp": "double",  // e.g., 22.0
  "max_temp": "double",  // e.g., 80.5
  "image_url": "string"  // Signed GCS URL, e.g., "gs://wp-ai-bucket/photos/thermal_images/wpi_12.png?signature=..."
}
```

### Enriched Model: gridpulse.enriched (JSON, Derived in Flink)
```json
// Example Event
{
  "event_id": "string",  // Carried from ingress
  "drone_id": "string",
  "ts": "long",
  "lat": "double",
  "lon": "double",
  "ambient_temp": "double",
  "max_temp": "double",
  "image_url": "string",
  "temp_delta": "double"  // Derived
}
```

### Output Model: gridpulse.anomalies (JSON)
```json
// Example Event
{
  "event_id": "string",  // Carried for lineage
  "drone_id": "string",
  "ts": "long",
  "lat": "double",
  "lon": "double",
  "defect_type": "string",  // e.g., "hotspot"
  "risk_score": "int",  // e.g., 96
  "explanation": "string",  // e.g., "High temp delta with bright spot."
  "action": "string"  // e.g., "Critical - Dispatch crew"
}
```

- **Lineage Tracking**: Use event_id (UUID generated at ingest) + ts to link events (origin in frames → enriched → anomalies). Add to all models for explicit tracing.

## Testing Strategy

### Test Types & Coverage
- **Unit Tests**: Simulator code (Python unittest for event generation/UUID); Flink SQL snippets (manual in editor for functions like CONCAT/CAST/ML_PREDICT).
- **Integration Tests**: E2E flow—run simulator → verify JSON in topics (Control Center) → Flink output → UI alerts (events popping up, map updates with flying drone/red pins, left sidebar sync).
- **Functional Tests**: 
  - Normal: Low temp_delta (<25) → no agent call, green pins.
  - Hotspot: High temp_delta (>25, e.g., for wpi_12.png) → Gemini detects → anomaly JSON with risk >80 → red pin/pop-up, action "Dispatch".
  - Edge: Invalid URL → graceful fail (defect_type "none"); no events → empty UI feed/map.
- **Performance Tests**: Simulate 50 events/sec → measure latency (<2s ingest-to-alert) in Control Center/UI.
- **Lineage Tests**: Query BigQuery with event_id/ts to trace a sample event from origin to sink.
- **UI-Specific Tests**: Events pop in left feed as simulator runs; drone "flies" on map (animated path from lat/lon); red for hotspots (visual/color-coded pins).

### Tools & Approach
- **Manual**: Confluent Control Center for topic inspection; Flink Logs for errors; browser dev tools for UI (e.g., React state updates).
- **Automated**: Python script to inject test events (fixed high/low temps, invalid URLs); assert outputs in Kafka consumer/UI snapshots.
- **Strategy**: 80% coverage on core flow; run daily in demo prep. Use free tiers—test with 100 events, including wpi_12.png for hotspot validation. Include visual validation (e.g., screenshot map with red pins).