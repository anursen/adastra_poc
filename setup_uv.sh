#!/bin/bash

# Restaurant Menu API Setup Script (UV Modern Approach)

echo "🍕 Setting up Restaurant Menu API with uv..."

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ uv is not installed. Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.cargo/bin:$PATH"
    
    # Check again if uv is available
    if ! command -v uv &> /dev/null; then
        echo "❌ Failed to install uv. Please install it manually:"
        echo "   curl -LsSf https://astral.sh/uv/install.sh | sh"
        exit 1
    fi
fi

# Initialize uv project (this will create .venv automatically)
echo "📦 Creating virtual environment with Python 3.11 and installing dependencies..."
uv venv --python 3.11
source .venv/bin/activate
uv pip install -r requirements.txt

echo "✅ Setup complete!"
echo ""
echo "🚀 To run the API (choose one):"
echo ""
echo "📦 Using uv run (recommended):"
echo "   uv run python menu/menu_api.py"
echo "   uv run python menu_api_flask.py"
echo ""
echo "🔧 Or activate environment manually:"
echo "   source .venv/bin/activate"
echo "   python menu_api.py"
echo ""
echo "🧪 To run tests:"
echo "   uv run python test_api.py"
echo ""
echo "📖 API will be available at: http://localhost:8000"
echo "📚 FastAPI docs at: http://localhost:8000/docs"