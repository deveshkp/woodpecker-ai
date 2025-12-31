#!/bin/bash
# GridPulse AI - Start Fresh Demo
# One-command script to cleanup and start everything fresh

cd "$(dirname "$0")"

echo "╔═══════════════════════════════════════════════════════════════════════════╗"
echo "║                                                                           ║"
echo "║                   🚀 STARTING FRESH GRIDPULSE AI DEMO 🚀                  ║"
echo "║                                                                           ║"
echo "╚═══════════════════════════════════════════════════════════════════════════╝"
echo ""

# Step 1: Cleanup
echo "🧹 Step 1: Cleaning up old data..."
./cleanup_demo.sh

echo ""
echo "═══════════════════════════════════════════════════════════════════════════"
echo ""
echo "✨ Demo Environment Ready!"
echo ""
echo "📊 Current State:"
echo "   • Dashboard: Running at http://localhost:8000"
echo "   • Topics: Empty (0 events)"
echo "   • Statistics: 0/0/0"
echo "   • Retention: 5 seconds"
echo ""
echo "🎬 To Start Demo:"
echo ""
echo "   Terminal 1 (Dashboard - already running):"
echo "   ✅ Backend running"
echo ""
echo "   Terminal 2 (Simulator):"
echo "   ./run_simulator.sh"
echo ""
echo "   Terminal 3 (AI Consumer):"
echo "   ./run_ai_consumer.sh"
echo ""
echo "═══════════════════════════════════════════════════════════════════════════"
echo ""
echo "💡 Tips:"
echo "   • Refresh browser to see 0/0/0 stats"
echo "   • Old data expires after 5 seconds"
echo "   • Run ./cleanup_demo.sh anytime to reset"
echo ""
echo "🎉 Ready to demo! Start your simulator and AI consumer!"
echo ""
