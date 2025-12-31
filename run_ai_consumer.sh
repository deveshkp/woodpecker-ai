#!/bin/bash

# GridPulse AI - Run AI Detection Consumer

echo "🤖 GridPulse AI - AI Detection Consumer"
echo "========================================"
echo ""

# Check if virtual environment is activated
if [[ -z "$VIRTUAL_ENV" ]]; then
    echo "⚠️  Virtual environment not activated!"
    echo "Run: source venv/bin/activate"
    echo ""
    exit 1
fi

# Check if .env exists
if [[ ! -f .env ]]; then
    echo "❌ .env file not found!"
    exit 1
fi

# Parse command line arguments
MAX_EVENTS=${1:-}

if [[ -z "$MAX_EVENTS" ]]; then
    echo "🎬 Running AI detection consumer (unlimited)..."
    echo "   Press Ctrl+C to stop"
    echo ""
    python ai_integration/ai_consumer.py
else
    echo "🎬 Running AI detection consumer (max $MAX_EVENTS events)..."
    echo ""
    python ai_integration/ai_consumer.py --max-events "$MAX_EVENTS"
fi

echo ""
echo "✅ Done!"
