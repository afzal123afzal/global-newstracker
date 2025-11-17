# Global News Topic Tracker

A Python application that scrapes Google News, analyzes trending topics, and provides AI-powered summaries using Groq's LLM API.

## Features

- 🔍 Scrapes Google News for trending topics
- 🤖 AI-powered topic summarization using Groq LLM
- 📊 Topic analysis and trending detection
- 🌍 Global news coverage
- 📈 Real-time trending topic tracking
- 🌐 **Web UI with interactive dashboard** (New!)
- 💻 Command-line interface with rich output
- 📁 Automatic result saving
- 🔄 Continuous monitoring mode

## Quick Start

### 1. Setup

**Option A: Virtual Environment (Recommended)**
```bash
# Run the virtual environment setup script
bash setup_venv.sh

# Activate the virtual environment
source venv/bin/activate
```

**Option B: Manual Setup**
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Or run the setup script
python3 setup.py
```

### 2. Configure API Key

Create a `.env` file with your Groq API key:
```bash
echo "GROQ_API_KEY=your_actual_groq_api_key_here" > .env
```

### 3. Run the Application

#### Option A: Web Interface (Recommended) 🌐

```bash
# Install web dependencies if not already installed
pip install streamlit plotly

# Run the web UI
streamlit run web_ui.py

# Or use the convenience script
bash start_web.sh
```

The web interface will open in your browser at `http://localhost:8501` with:
- 📊 Interactive dashboard with charts and metrics
- 🔥 Trending topics with detailed article views
- 🤖 AI-powered summaries with key insights
- 📈 Analytics and visualization
- ⚙️ Settings and data export

#### Option B: Command Line Interface

```bash
# Check setup and configuration
python3 main.py setup

# Track trending topics
python3 main.py track

# Generate AI summaries
python3 main.py summarize

# Generate comprehensive report
python3 main.py report

# Run continuous monitoring (every 5 minutes)
python3 main.py monitor
```

## Detailed Usage

### Command Line Interface

```bash
# Track trending topics only
python3 main.py track --save

# Generate summaries for current topics
python3 main.py summarize --save

# Generate comprehensive report
python3 main.py report --save

# Monitor continuously with custom interval
python3 main.py monitor --interval 10

# Run example script
python3 example.py
```

### Programmatic Usage

```python
from main import NewsTracker

# Initialize tracker
tracker = NewsTracker()

# Track trending topics
topics = tracker.track_trending_topics()

# Generate AI summaries
summaries = tracker.summarize_topics(topics)

# Generate comprehensive report
report = tracker.generate_report(summaries)
```

## Configuration

### Environment Variables

Create a `.env` file with:
```
GROQ_API_KEY=your_groq_api_key_here
```

### Configuration Options

Edit `config.py` to customize:
- **News Sources**: RSS feeds to monitor
- **Update Intervals**: How often to check for updates
- **Topic Categories**: Categories to track
- **Summary Preferences**: AI model settings
- **Output Settings**: File formats and locations

### Available Groq Models

- `llama-3.1-8b-instant` (default) - Fast and efficient, latest Llama 3.1 model
- `llama3-8b-8192` - Previous Llama 3 model
- `mixtral-8x7b-32768` - More capable but slower

## Output Files

Results are automatically saved to the `outputs/` directory:

- `trending_topics_YYYYMMDD_HHMMSS.json` - Raw trending topics data
- `topic_summaries_YYYYMMDD_HHMMSS.json` - AI-generated summaries
- `trending_report_YYYYMMDD_HHMMSS.txt` - Comprehensive analysis report

## Features Explained

### Trending Topic Detection

- Analyzes multiple Google News RSS feeds
- Groups related articles by topic similarity
- Calculates trending scores based on article count and recency
- Tracks topic momentum and growth patterns

### AI-Powered Summarization

- Uses Groq's fast LLM models for real-time analysis
- Generates concise summaries of complex topics
- Provides key insights and implications
- Identifies emerging trends and patterns

### Topic Analysis

- Sentiment analysis of trending topics
- Category distribution analysis
- Source diversity tracking
- Keyword extraction and analysis
- Historical trend tracking

## Troubleshooting

### Common Issues

1. **"Groq API key not configured"**
   - Make sure your `.env` file contains `GROQ_API_KEY=your_actual_key`
   - Verify your Groq API key is valid

2. **"Failed to fetch test articles"**
   - Check your internet connection
   - Some news sources might be temporarily unavailable

3. **"No trending topics found"**
   - This can happen if all news sources are down
   - Try running the command again in a few minutes

### Getting Help

- Check the logs in the console output
- Verify your configuration with `python3 main.py setup`
- Ensure all dependencies are installed correctly

## User Interfaces

### 🌐 Web Interface
- Modern, interactive dashboard
- Real-time data visualization
- Search and filter capabilities
- Export data functionality
- Responsive design

### 💻 Command Line Interface
- Terminal-based interaction
- Rich formatted output
- Continuous monitoring mode
- Batch processing capabilities

## Requirements

- Python 3.8+
- Internet connection
- Groq API key (for AI features)
- Required packages listed in `requirements.txt`

## Screenshots

### Web UI Features:
- 📊 **Dashboard**: Overview metrics, trending velocity, and category distribution
- 🔥 **Trending Topics**: Detailed topic analysis with articles
- 🤖 **AI Summaries**: AI-powered insights and key takeaways
- 📈 **Analytics**: Sentiment analysis, keyword trends, and source diversity
- ⚙️ **Settings**: Configuration and data export

## License

This project is open source and available under the MIT License.
