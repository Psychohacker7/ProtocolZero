#!/bin/bash

# Quick Start Script for Protocol: Zero
# This script sets up and runs the application locally

set -e

echo "======================================"
echo "Protocol: Zero - Quick Start"
echo "======================================"
echo ""

# Check Python version
if ! command -v python3.13 &> /dev/null; then
    echo "❌ Python 3.13 is required but not installed."
    echo "   Modal requires Python 3.13 (not 3.14+)"
    echo "   Install with: brew install python@3.13"
    exit 1
fi

echo "✅ Python 3.13 found: $(python3.13 --version)"
echo ""

# Check for API keys
if [ -z "$GEMINI_API_KEY" ]; then
    echo "⚠️  GEMINI_API_KEY not set"
    echo "   Please set it with: export GEMINI_API_KEY='your-key-here'"
    echo "   Get your key from: https://makersuite.google.com/app/apikey"
    echo ""
    read -p "Continue without Gemini API key? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment with Python 3.13..."
    python3.13 -m venv venv
fi

echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

echo ""
echo "✅ All dependencies installed!"
echo ""

# Create data directory
mkdir -p data

# Load .env if exists
if [ -f ".env" ]; then
    echo "📝 Loading environment variables from .env..."
    export $(cat .env | grep -v '^#' | xargs)
fi

echo "======================================"
echo "🚀 Starting Protocol: Zero..."
echo "======================================"
echo ""
echo "Access the UI at: http://localhost:7860"
echo ""
echo "Press Ctrl+C to stop"
echo ""

# Run the application
python backend/gradio_app.py
