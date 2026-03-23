#!/bin/bash

# Navigate to project directory
cd "$(dirname "$0")"

# Load environment variables from .env file
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
    echo "✅ Loaded HuggingFace token from .env"
else
    echo "⚠️  Warning: .env file not found!"
    echo "   Create .env from .env.sample and add your token"
fi

echo "========================================="
echo "LLM Cultural Bias Detection System"
echo "========================================="
echo ""
echo "Loading model (this may take 2-5 minutes on first run)..."
echo ""

# Run the app
python app.py
