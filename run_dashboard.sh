#!/bin/bash
# GridPulse AI Dashboard Launcher

echo "🚀 Starting GridPulse AI Dashboard..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "   Run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Check .env file
if [ ! -f ".env" ]; then
    echo "❌ .env file not found!"
    exit 1
fi

echo "✅ Environment ready"
echo ""

# Start backend server in background
echo "🔧 Starting backend API server..."
cd dashboard/backend
python -c "
import sys
sys.path.insert(0, '../..')
from dashboard.backend.app import app
import uvicorn
uvicorn.run(app, host='0.0.0.0', port=8000, log_level='info')
" &
BACKEND_PID=$!
cd ../..

echo "✅ Backend running at http://localhost:8000"
echo "   PID: $BACKEND_PID"
echo ""

# Wait for backend to start
sleep 3

# Open frontend in browser
echo "🌐 Opening dashboard in browser..."
if command -v open &> /dev/null; then
    open dashboard/frontend/index.html
elif command -v xdg-open &> /dev/null; then
    xdg-open dashboard/frontend/index.html
else
    echo "   Manual: Open dashboard/frontend/index.html in your browser"
fi

echo ""
echo "============================================================"
echo "✨ Woodpecker AI Dashboard is LIVE!"
echo "   Finding Hidden Opportunities"
echo "============================================================"
echo ""
echo "📊 Dashboard: file://$(pwd)/dashboard/frontend/index.html"
echo "🔌 Backend API: http://localhost:8000"
echo "📡 WebSocket: ws://localhost:8000/ws/stream"
echo ""
echo "🎬 Next steps:"
echo "   1. Dashboard should open automatically"
echo "   2. Run simulator: ./run_simulator.sh"
echo "   3. Run AI consumer: ./run_ai_consumer.sh"
echo "   4. Watch real-time detections on the dashboard!"
echo ""
echo "Press Ctrl+C to stop the dashboard"
echo "============================================================"
echo ""

# Wait for Ctrl+C
trap "echo '' && echo '🛑 Stopping dashboard...' && kill $BACKEND_PID && echo '✅ Dashboard stopped' && exit" INT

# Keep script running
wait $BACKEND_PID
