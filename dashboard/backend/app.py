"""
Woodpecker AI Dashboard - Backend API
Finding Hidden Opportunities
FastAPI server with WebSocket support for real-time streaming
"""

import os
import json
import asyncio
from typing import List, Dict
from datetime import datetime
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from confluent_kafka import Consumer, KafkaError
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Woodpecker AI Dashboard API")

# CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Kafka configuration
import time
KAFKA_CONFIG = {
    'bootstrap.servers': os.getenv('KAFKA_BOOTSTRAP_SERVERS'),
    'security.protocol': 'SASL_SSL',
    'sasl.mechanisms': 'PLAIN',
    'sasl.username': os.getenv('KAFKA_API_KEY'),
    'sasl.password': os.getenv('KAFKA_API_SECRET'),
    'group.id': f'dashboard-consumer-{int(time.time())}',  # Unique group ID each restart
    'auto.offset.reset': 'latest'
}

# Global stats - reset on each startup
def get_fresh_stats():
    return {
        'total_events': 0,
        'hotspots_detected': 0,
        'avg_risk_score': 0,
        'last_updated': None
    }

stats = get_fresh_stats()

# Store historical events for browser refresh
historical_events = []  # All drone movements
historical_anomalies = []  # All AI detections

class KafkaStreamManager:
    """Manages Kafka consumers and WebSocket connections"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.anomalies_consumer = None
    
    async def connect(self, websocket: WebSocket):
        """Accept new WebSocket connection"""
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"✅ Client connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        """Remove WebSocket connection"""
        self.active_connections.remove(websocket)
        print(f"❌ Client disconnected. Total connections: {len(self.active_connections)}")
    
    async def broadcast(self, message: dict):
        """Send message to all connected clients"""
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                print(f"Error broadcasting to client: {e}")
    
    async def stream_anomalies(self):
        """Stream ALL events from frames topic to show drone movement"""
        # Subscribe to FRAMES topic to see all events (not just anomalies)
        frames_config = KAFKA_CONFIG.copy()
        frames_config['group.id'] = 'dashboard-frames-consumer'
        
        self.anomalies_consumer = Consumer(frames_config)
        self.anomalies_consumer.subscribe(['gridpulse.frames'])
        
        print("🎬 Starting Kafka frames stream (all events for drone movement)...")
        
        # Also consume anomalies for AI results
        anomalies_config = KAFKA_CONFIG.copy()
        anomalies_config['group.id'] = 'dashboard-anomalies-consumer'
        anomalies_consumer = Consumer(anomalies_config)
        anomalies_consumer.subscribe(['gridpulse.anomalies'])
        
        while True:
            # Poll frames for drone movement
            msg = self.anomalies_consumer.poll(timeout=0.5)
            
            if msg and not msg.error():
                try:
                    # Parse frame event
                    event = json.loads(msg.value().decode('utf-8'))
                    
                    # Calculate temp_delta
                    temp_delta = event.get('max_temp', 0) - event.get('ambient_temp', 0)
                    event['temp_delta'] = temp_delta
                    
                    # Update stats
                    stats['total_events'] += 1
                    stats['last_updated'] = datetime.now().isoformat()
                    
                    # Store in history
                    historical_events.append(event)
                    if len(historical_events) > 100:  # Keep last 100
                        historical_events.pop(0)
                    
                    # Send as drone movement event
                    message = {
                        'type': 'drone_move',
                        'data': event,
                        'timestamp': datetime.now().isoformat()
                    }
                    
                    await self.broadcast(message)
                    
                    # Also send updated stats
                    stats_message = {
                        'type': 'stats',
                        'data': stats
                    }
                    await self.broadcast(stats_message)
                    
                    print(f"🚁 Drone moved to: ({event['lat']:.4f}, {event['lon']:.4f}) temp_delta={temp_delta:.1f}°C")
                    
                except Exception as e:
                    print(f"Error processing frame: {e}")
            
            # Poll anomalies for AI results
            anomaly_msg = anomalies_consumer.poll(timeout=0.5)
            
            if anomaly_msg and not anomaly_msg.error():
                try:
                    # Parse anomaly
                    anomaly = json.loads(anomaly_msg.value().decode('utf-8'))
                    
                    # Update stats
                    if anomaly.get('defect_type') == 'hotspot':
                        stats['hotspots_detected'] += 1
                    
                    risk_score = anomaly.get('risk_score', 0)
                    if stats['avg_risk_score'] == 0:
                        stats['avg_risk_score'] = risk_score
                    else:
                        stats['avg_risk_score'] = (stats['avg_risk_score'] + risk_score) / 2
                    
                    # Store in history
                    historical_anomalies.append(anomaly)
                    if len(historical_anomalies) > 100:  # Keep last 100
                        historical_anomalies.pop(0)
                    
                    # Format for frontend
                    message = {
                        'type': 'anomaly',
                        'data': anomaly,
                        'timestamp': datetime.now().isoformat()
                    }
                    
                    # Broadcast to all clients
                    await self.broadcast(message)
                    
                    # Also send updated stats
                    stats_message = {
                        'type': 'stats',
                        'data': stats
                    }
                    await self.broadcast(stats_message)
                    
                    print(f"📡 AI Result: {anomaly['defect_type']} (risk: {anomaly['risk_score']})")
                    
                except Exception as e:
                    print(f"Error processing anomaly: {e}")
            
            await asyncio.sleep(0.1)

# Global stream manager
stream_manager = KafkaStreamManager()

@app.on_event("startup")
async def startup_event():
    """Start Kafka consumer on app startup"""
    asyncio.create_task(stream_manager.stream_anomalies())

@app.get("/")
async def root():
    """Health check"""
    return {
        "status": "online",
        "service": "GridPulse AI Dashboard API",
        "version": "1.0.0"
    }

@app.get("/api/stats")
async def get_stats():
    """Get current statistics"""
    return stats

@app.get("/api/events")
async def get_events():
    """Get historical events for browser refresh"""
    return {
        'events': historical_events[-100:],  # Last 100 events
        'anomalies': historical_anomalies[-100:]  # Last 100 anomalies
    }

@app.websocket("/ws/stream")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time anomaly streaming"""
    await stream_manager.connect(websocket)
    
    try:
        # Send initial stats
        await websocket.send_json({
            'type': 'stats',
            'data': stats
        })
        
        # Keep connection alive
        while True:
            # Wait for client messages (ping/pong)
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
                if data == "ping":
                    await websocket.send_text("pong")
            except asyncio.TimeoutError:
                # Send periodic stats update
                await websocket.send_json({
                    'type': 'stats',
                    'data': stats
                })
    
    except WebSocketDisconnect:
        stream_manager.disconnect(websocket)
    except Exception as e:
        print(f"WebSocket error: {e}")
        stream_manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
