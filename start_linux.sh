#!/bin/bash
# Quick Start Guide for Linux - Global News Topic Tracker
# This script will help you get started quickly

echo "🚀 Global News Topic Tracker - Linux Setup"
echo "=========================================="
echo ""

# Check Python3
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 is not installed. Please install it first:"
    echo "   sudo apt-get install python3 python3-pip python3-venv"
    exit 1
fi

echo "✅ Python3 found: $(python3 --version)"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Check if dependencies are installed
if ! python3 -c "import groq" 2>/dev/null; then
    echo "📥 Installing dependencies..."
    pip install --upgrade pip
    pip install -r requirements.txt
    echo "✅ Dependencies installed"
else
    echo "✅ Dependencies already installed"
fi

# Check for .env file
if [ ! -f .env ] || grep -q "your_groq_api_key_here" .env; then
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env file and add your Groq API key:"
    echo "   nano .env"
    echo ""
    echo "   Change this line:"
    echo "   GROQ_API_KEY=your_groq_api_key_here"
    echo ""
    echo "   To:"
    echo "   GROQ_API_KEY=your_actual_api_key_from_groq"
    echo ""
    read -p "Press Enter to continue after adding your API key..."
fi

# Create output directories
mkdir -p outputs logs
echo "✅ Output directories ready"
echo ""

echo "🎉 Setup Complete!"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📝 HOW TO START THE APPLICATION:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "1. Make sure virtual environment is activated:"
echo "   source venv/bin/activate"
echo ""
echo "2. Check your setup:"
echo "   python3 main.py setup"
echo ""
echo "3. Start tracking trending topics:"
echo "   python3 main.py track"
echo ""
echo "4. Generate AI summaries:"
echo "   python3 main.py summarize"
echo ""
echo "5. Generate comprehensive report:"
echo "   python3 main.py report"
echo ""
echo "6. Run continuous monitoring (every 5 minutes):"
echo "   python3 main.py monitor"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "💡 Quick Start (single command):"
echo "   python3 main.py track"
echo ""
echo "Press Ctrl+C to stop any running process"
echo ""






