#!/bin/bash

# GridPulse AI - Run Simulator Script

echo "🚀 GridPulse AI Drone Simulator"
echo "================================"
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
    echo "Please create .env file with your credentials"
    exit 1
fi

# Parse command line arguments - DEFAULT: 34 events (1 per image)
if [[ "$1" == "test" ]]; then
    echo "🧪 Running connection test..."
    python simulator/drone_simulator.py --test
    exit 0
elif [[ "$1" == "quick" ]]; then
    echo "⚡ Running quick test (17 images)..."
    RUNTIME=17
    RATE=1
elif [[ "$1" == "full" ]] || [[ -z "$1" ]]; then
    echo "🚁 Running full simulation (34 images)..."
    RUNTIME=34
    RATE=1
else
    # Custom parameters
    RUNTIME=${1:-34}
    RATE=${2:-1}
fi

if [[ "$1" != "test" ]]; then
    echo "🎬 Running full simulation..."
    echo "   Runtime: $RUNTIME seconds"
    echo "   Rate: $RATE events/second"
    echo ""
    python simulator/drone_simulator.py --runtime "$RUNTIME" --rate "$RATE"
fi

echo ""
echo "✅ Done!"
