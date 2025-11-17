#!/bin/bash
# Virtual environment setup script for Global News Topic Tracker

echo "🔧 Setting up Virtual Environment for Global News Topic Tracker"
echo "=============================================================="

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp env_example.txt .env
    echo "⚠️  Please edit .env file and add your actual Groq API key"
fi

# Create output directories
echo "Creating output directories..."
mkdir -p outputs logs

echo ""
echo "✅ Setup completed successfully!"
echo ""
echo "To use the application:"
echo "1. Activate the virtual environment: source venv/bin/activate"
echo "2. Edit .env file with your Groq API key"
echo "3. Run: python main.py setup"
echo "4. Run: python main.py track"
echo ""
echo "To deactivate the virtual environment: deactivate"





