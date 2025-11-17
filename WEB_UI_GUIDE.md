# 🌐 Global News Tracker - Web UI Guide

## Quick Start

### Launch the Web Interface

```bash
# Option 1: Using the convenience script
bash start_web.sh

# Option 2: Direct command
streamlit run web_ui.py

# Option 3: Specify custom port
streamlit run web_ui.py --server.port 8502
```

The web interface will open automatically in your browser at `http://localhost:8501`

## Features Overview

### 📊 Dashboard Page
The main overview page showing:
- **Key Metrics**: Total topics, articles, categories, and news sources
- **Top Trending Topics Table**: Ranked list with scores and metadata
- **Category Distribution Chart**: Pie chart showing topic distribution by category
- **Trending Velocity Gauge**: Real-time trending activity level
- **Sentiment Analysis**: Overall sentiment breakdown with distribution charts

**Features:**
- Auto-refresh button to update topics
- Visual charts and graphs for easy analysis
- Color-coded metrics for quick insights

### 🔥 Trending Topics Page
Detailed view of all trending topics:
- **Search Functionality**: Find topics by keyword
- **Sorting Options**: Sort by trending score, article count, or source diversity
- **Expandable Topic Cards**: Click to see full details
  - Trending score and article count
  - List of related articles with links
  - Source information
  - Categories

**Use Cases:**
- Research specific topics
- Track article coverage
- Analyze source diversity per topic

### 🤖 AI Summaries Page
AI-powered intelligent summaries:
- **AI Generated Summaries**: Concise summaries of each trending topic
- **Key Insights**: Bullet points with actionable insights
- **Search Functionality**: Find summaries by keyword
- **Detailed Metadata**: Sources, categories, and generation timestamp

**Benefits:**
- Get instant context on trending topics
- Understand why topics are trending
- Discover key implications and patterns

### 📈 Analytics Page
Advanced analytics and visualizations:
- **Topic Trends**: Histogram of trending scores and article counts
- **Source Analysis**: Bar chart showing top news sources
- **Keyword Analysis**: Top 15 most mentioned keywords
- **Trending Velocity**: Overall activity metrics

**Insights:**
- Identify trending patterns
- Discover emerging keywords
- Understand source coverage diversity

### ⚙️ Settings Page
Configuration and data management:
- **API Status**: Check Groq API key configuration
- **Application Settings**: View current configuration
- **Export Functionality**: Download topics as JSON
- **Metrics**: System status and statistics

**Actions:**
- Verify API configuration
- Export data for external analysis
- View system settings

## Navigation

### Sidebar Features

1. **Navigation Menu**: Switch between different pages
2. **Refresh Topics Button**: Fetch latest trending topics from news sources
3. **Generate Summaries Button**: Create AI-powered summaries (requires API key)
4. **Last Updated Time**: Shows when data was last refreshed
5. **Status Indicators**:
   - API key configuration status
   - Number of topics loaded
   - Number of summaries available

## Workflow

### Typical Workflow

1. **Launch**: Run `streamlit run web_ui.py`
2. **Fetch Data**: Click "Refresh Topics" in the sidebar
3. **Explore**: Navigate to different pages to explore data
4. **Generate AI Summaries**: Click "Generate Summaries" for AI insights
5. **Analyze**: Use Analytics page for deep insights
6. **Export**: Download data from Settings page

### Advanced Workflow

1. **Monitor Trends**: Regularly refresh topics to track changes
2. **Compare Sources**: Use analytics to see which sources are most active
3. **Track Keywords**: Identify emerging keywords over time
4. **Generate Reports**: Use summaries for comprehensive analysis
5. **Export Data**: Save results for historical analysis

## Tips & Tricks

### For Best Results

1. **Keep API Key Configured**: Ensure Groq API key is set in `.env` file for AI features
2. **Regular Refresh**: Click "Refresh Topics" periodically to stay updated
3. **Use Search**: Take advantage of search functionality to find specific topics
4. **Export Data**: Save interesting data sets for later analysis
5. **Check Analytics**: Use analytics page to understand broader trends

### Performance

- **Caching**: Data is cached for better performance
- **Responsive**: Works on desktop and tablet devices
- **Interactive**: All charts are interactive - hover for details
- **Real-time**: Refresh button fetches latest data instantly

## Troubleshooting

### Common Issues

1. **"API Key not configured"**
   - Set `GROQ_API_KEY` in `.env` file
   - Restart the application

2. **"No topics available"**
   - Click "Refresh Topics" button
   - Check internet connection
   - Verify news sources are accessible

3. **Port already in use**
   - Use a different port: `streamlit run web_ui.py --server.port 8502`
   - Close other Streamlit applications

4. **Missing visualizations**
   - Ensure data is loaded (click "Refresh Topics")
   - Some features require API key configuration

## Keyboard Shortcuts

- **Tab**: Navigate between elements
- **Enter**: Submit forms/search
- **Escape**: Close modals
- **R**: Refresh page (browser)

## Browser Support

- ✅ Chrome (Recommended)
- ✅ Firefox
- ✅ Safari
- ✅ Edge
- ⚠️ Internet Explorer (Not supported)

## System Requirements

- Python 3.8+
- 4GB+ RAM recommended
- Stable internet connection
- Modern web browser

## For Developers

### Customization

Edit `web_ui.py` to customize:
- Page layouts
- Chart types
- Color schemes
- Metrics displayed

### Adding New Pages

```python
# In web_ui.py, add new page
elif page == "New Page":
    show_new_page()
```

### Extending Functionality

The web UI uses the same backend modules as the CLI:
- `news_scraper.py` - News fetching
- `groq_summarizer.py` - AI summarization
- `topic_analyzer.py` - Topic analysis
- `config.py` - Configuration

## Support

For issues or questions:
1. Check this guide first
2. Review README.md for general setup
3. Check logs in console output
4. Verify API key configuration






