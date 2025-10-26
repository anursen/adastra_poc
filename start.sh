#!/bin/bash

# Adastra POC Startup Script - UV Version

echo "🍕 Adastra POC - Restaurant Order System"
echo "========================================"

# Check if uv is available
if ! command -v uv &> /dev/null; then
    echo "❌ UV is required but not installed."
    echo "   Install with: curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

# Check if we're in the right directory
if [ ! -f "main.py" ]; then
    echo "❌ Please run this script from the adastra_poc directory"
    exit 1
fi

# Check if uv.lock exists and sync dependencies
if [ -f "uv.lock" ]; then
    echo "📦 Syncing dependencies with uv..."
    uv sync
    echo ""
elif [ -f "pyproject.toml" ]; then
    echo "📦 Installing dependencies with uv..."
    uv sync
    echo ""
fi

# Check for OpenAI API key
if [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠️  Warning: OPENAI_API_KEY environment variable not set"
    echo "   The order agent may not work without an OpenAI API key"
    echo ""
    echo "   Set it with: export OPENAI_API_KEY='your-key-here'"
    echo ""
fi

echo "🚀 Starting the Adastra POC system..."
echo ""

# Function to handle cleanup on script exit
cleanup() {
    echo ""
    echo "🛑 Shutting down services..."
    # Kill background processes
    if [ ! -z "$API_PID" ]; then
        kill $API_PID 2>/dev/null
    fi
    exit 0
}

# Set trap for cleanup
trap cleanup SIGINT SIGTERM

# Start the Restaurant API server in the background
echo "🚀 Starting Restaurant API server..."
uv run python restaurant_api/menu_api.py &
API_PID=$!

# Wait a moment for the API to start
sleep 3

# Check if API is running
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Restaurant API is running at: http://localhost:8000"
    echo "📖 API Documentation: http://localhost:8000/docs"
    echo ""
else
    echo "⚠️  Restaurant API may not be ready yet. Continuing..."
    echo ""
fi

echo "🤖 Starting Order Agent (Interactive Mode)..."
echo "   You can now take telephone orders from customers!"
echo "   Type your messages as if you're a customer calling in."
echo "   Type 'quit' to exit the system."
echo ""
echo "============================================================"

# Start the Order Agent in interactive mode
uv run python agent/order_agent.py

# Cleanup when agent exits
#cleanup