#!/bin/bash
# GridPulse AI - Demo Cleanup Script (Shell wrapper for Python script)

# Activate virtual environment and run Python cleanup
cd "$(dirname "$0")"

if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "   Run: ./setup.sh"
    exit 1
fi

source venv/bin/activate
python cleanup_demo.py
