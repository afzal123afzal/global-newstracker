#!/bin/bash

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Check if streamlit is installed
if ! python -c "import streamlit" 2>/dev/null; then
    echo "Installing Streamlit..."
    pip install streamlit plotly
fi

# Run the Streamlit app
echo "Starting Global News Tracker Web UI..."
streamlit run web_ui.py --server.port 8501 --server.address localhost






