#!/usr/bin/env python3
"""
Global News Topic Tracker - Web UI
Streamlit-based web interface for tracking trending news
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import json
import os
from news_scraper import GoogleNewsScraper
from groq_summarizer import GroqSummarizer
from topic_analyzer import TopicAnalyzer
import config

# Page configuration
st.set_page_config(
    page_title="Global News Tracker",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
    }
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 5px;
        padding: 0.5rem 2rem;
        font-weight: bold;
    }
    .stButton>button:hover {
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'topics' not in st.session_state:
    st.session_state.topics = []
if 'summaries' not in st.session_state:
    st.session_state.summaries = []
if 'analysis' not in st.session_state:
    st.session_state.analysis = {}
if 'last_update' not in st.session_state:
    st.session_state.last_update = None

# Initialize components
@st.cache_resource
def init_components(model_name: str = None):
    """Initialize scraper, analyzer, and summarizer."""
    import importlib
    # Reload config to get latest model setting
    importlib.reload(config)
    
    scraper = GoogleNewsScraper(config.MAX_ARTICLES_PER_TOPIC)
    analyzer = TopicAnalyzer()
    
    summarizer = None
    if config.GROQ_API_KEY and config.GROQ_API_KEY != 'your_groq_api_key_here':
        # Use provided model_name or fall back to config
        model = model_name if model_name else config.GROQ_MODEL
        summarizer = GroqSummarizer(config.GROQ_API_KEY, model)
    
    return scraper, analyzer, summarizer

def fetch_trending_topics():
    """Fetch trending topics and update session state."""
    with st.spinner("🔄 Fetching trending topics from global news sources..."):
        try:
            # Reload config to ensure we have latest settings
            import importlib
            importlib.reload(config)
            
            scraper, analyzer, _ = init_components()
            
            # Fetch topics
            topics = scraper.get_trending_topics(config.NEWS_SOURCES)
            
            # Analyze patterns
            analysis = analyzer.analyze_trending_patterns(topics)
            
            # Update session state
            st.session_state.topics = topics
            st.session_state.analysis = analysis
            st.session_state.last_update = datetime.now()
            
            return True
        except Exception as e:
            st.error(f"Error fetching topics: {str(e)}")
            return False

def generate_summaries():
    """Generate AI summaries for topics."""
    with st.spinner("🤖 Generating AI summaries..."):
        try:
            # Reload config to ensure we have the latest model
            import importlib
            importlib.reload(config)
            
            # Clear cache and reinitialize with current model
            init_components.clear()
            _, _, summarizer = init_components(config.GROQ_MODEL)
            
            if not summarizer:
                st.error("❌ Groq API key not configured. Please set up your API key in the .env file.")
                return False
            
            if not st.session_state.topics:
                st.warning("⚠️ No topics available. Please fetch topics first.")
                return False
            
            # Clear old summaries before generating new ones
            st.session_state.summaries = []
            
            summaries = summarizer.summarize_multiple_topics(st.session_state.topics)
            st.session_state.summaries = summaries
            
            return True
        except Exception as e:
            st.error(f"Error generating summaries: {str(e)}")
            return False

def main():
    """Main application."""
    
    # Sidebar
    with st.sidebar:
        st.title("📰 Global News Tracker")
        st.markdown("---")
        
        # Navigation
        page = st.selectbox(
            "Navigation",
            ["📊 Dashboard", "🔥 Trending Topics", "🤖 AI Summaries", "📈 Analytics", "⚙️ Settings"]
        )
        
        st.markdown("---")
        
        # Actions
        st.subheader("Quick Actions")
        
        if st.button("🔄 Refresh Topics", width='stretch'):
            if fetch_trending_topics():
                st.success("✅ Topics updated successfully!")
                st.rerun()
        
        if st.button("🤖 Generate Summaries", width='stretch'):
            if generate_summaries():
                st.success("✅ Summaries generated successfully!")
                st.rerun()
        
        # Display last update time
        if st.session_state.last_update:
            st.markdown("---")
            st.caption(f"Last updated: {st.session_state.last_update.strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Status
        st.markdown("---")
        st.subheader("Status")
        
        if config.GROQ_API_KEY and config.GROQ_API_KEY != 'your_groq_api_key_here':
            st.success("✅ API Key: Configured")
        else:
            st.error("❌ API Key: Not configured")
        
        st.info(f"📊 Topics: {len(st.session_state.topics)}")
        st.info(f"🤖 Summaries: {len(st.session_state.summaries)}")
    
    # Main content area
    if page == "📊 Dashboard":
        show_dashboard()
    elif page == "🔥 Trending Topics":
        show_trending_topics()
    elif page == "🤖 AI Summaries":
        show_summaries()
    elif page == "📈 Analytics":
        show_analytics()
    elif page == "⚙️ Settings":
        show_settings()

def show_dashboard():
    """Display dashboard overview."""
    st.markdown('<div class="main-header">📰 Global News Tracker</div>', unsafe_allow_html=True)
    st.markdown("### Real-time Trending Topics Analysis")
    
    # Check if data exists
    if not st.session_state.topics:
        st.warning("⚠️ No data available. Click 'Refresh Topics' in the sidebar to get started.")
        return
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Topics", len(st.session_state.topics))
    
    with col2:
        total_articles = sum(topic['article_count'] for topic in st.session_state.topics)
        st.metric("Total Articles", total_articles)
    
    with col3:
        if st.session_state.analysis.get('category_distribution'):
            categories = len(st.session_state.analysis['category_distribution'])
            st.metric("Categories", categories)
        else:
            st.metric("Categories", 0)
    
    with col4:
        if st.session_state.analysis.get('source_diversity'):
            sources = st.session_state.analysis['source_diversity'].get('total_sources', 0)
            st.metric("News Sources", sources)
        else:
            st.metric("News Sources", 0)
    
    st.markdown("---")
    
    # Top Topics Table
    st.subheader("🔥 Top Trending Topics")
    
    if st.session_state.topics:
        df = pd.DataFrame([
            {
                'Rank': i + 1,
                'Topic': topic['topic'][:80],
                'Score': round(topic['trending_score'], 2),
                'Articles': topic['article_count'],
                'Sources': len(topic['sources']),
                'Categories': ', '.join(topic['categories'][:2])
            }
            for i, topic in enumerate(st.session_state.topics[:10])
        ])
        
        st.dataframe(df, width='stretch', hide_index=True)
    
    # Category Distribution Chart
    if st.session_state.analysis.get('category_distribution'):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Category Distribution")
            cat_data = st.session_state.analysis['category_distribution']
            if cat_data:
                fig = px.pie(
                    values=list(cat_data.values()),
                    names=list(cat_data.keys()),
                    title="Topics by Category"
                )
                fig.update_traces(textposition='inside', textinfo='percent+label')
                st.plotly_chart(fig, width='stretch')
        
        with col2:
            st.subheader("📈 Trending Velocity")
            velocity = st.session_state.analysis.get('trending_velocity', 0)
            velocity_pct = velocity * 100
            
            fig = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=velocity_pct,
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Trending Velocity (%)"},
                gauge={'axis': {'range': [None, 100]},
                       'bar': {'color': "darkblue"},
                       'steps': [
                           {'range': [0, 33], 'color': "lightgray"},
                           {'range': [33, 66], 'color': "gray"}],
                       'threshold': {'line': {'color': "red", 'width': 4},
                                     'thickness': 0.75, 'value': 90}}))
            st.plotly_chart(fig, use_container_width=True)
    
    # Sentiment Analysis
    if st.session_state.analysis.get('sentiment_analysis'):
        st.subheader("😊 Sentiment Analysis")
        
        sentiment = st.session_state.analysis['sentiment_analysis']
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Avg Sentiment", f"{sentiment.get('average_sentiment', 0):.2f}")
        
        with col2:
            st.metric("😊 Positive", sentiment.get('positive_topics', 0))
        
        with col3:
            st.metric("😐 Neutral", sentiment.get('neutral_topics', 0))
        
        with col4:
            st.metric("😞 Negative", sentiment.get('negative_topics', 0))
        
        # Sentiment distribution
        if sentiment.get('sentiment_distribution'):
            fig = px.bar(
                x=['Positive', 'Neutral', 'Negative'],
                y=[
                    sentiment['sentiment_distribution'].get('positive', 0) * 100,
                    sentiment['sentiment_distribution'].get('neutral', 0) * 100,
                    sentiment['sentiment_distribution'].get('negative', 0) * 100
                ],
                title="Sentiment Distribution (%)"
            )
            fig.update_layout(yaxis_title="Percentage", xaxis_title="Sentiment")
            st.plotly_chart(fig, use_container_width=True)

def show_trending_topics():
    """Display trending topics in detail."""
    st.header("🔥 Trending Topics")
    
    if not st.session_state.topics:
        st.warning("⚠️ No topics available. Click 'Refresh Topics' in the sidebar.")
        return
    
    # Filter options
    col1, col2 = st.columns(2)
    
    with col1:
        sort_by = st.selectbox(
            "Sort by",
            ["Trending Score", "Article Count", "Number of Sources"]
        )
    
    with col2:
        search_term = st.text_input("🔍 Search topics", "")
    
    # Sort topics
    sorted_topics = st.session_state.topics.copy()
    if sort_by == "Trending Score":
        sorted_topics.sort(key=lambda x: x['trending_score'], reverse=True)
    elif sort_by == "Article Count":
        sorted_topics.sort(key=lambda x: x['article_count'], reverse=True)
    elif sort_by == "Number of Sources":
        sorted_topics.sort(key=lambda x: len(x['sources']), reverse=True)
    
    # Filter by search term
    if search_term:
        sorted_topics = [t for t in sorted_topics if search_term.lower() in t['topic'].lower()]
    
    # Display topics
    for i, topic in enumerate(sorted_topics):
        with st.expander(f"#{i+1}: {topic['topic'][:100]}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Trending Score", f"{topic['trending_score']:.2f}")
                st.metric("Article Count", topic['article_count'])
            
            with col2:
                st.metric("Sources", len(topic['sources']))
                st.metric("Categories", ', '.join(topic['categories']))
            
            # Articles
            st.markdown("### 📄 Related Articles")
            for article in topic['articles'][:5]:
                st.markdown(f"- **{article['title']}**")
                st.caption(f"Source: {article['source']} | Published: {article['published']}")
                if article.get('link'):
                    st.markdown(f"[Read More]({article['link']})")
            
            if len(topic['articles']) > 5:
                st.info(f"📊 Showing 5 of {len(topic['articles'])} articles")

def show_summaries():
    """Display AI-generated summaries."""
    st.header("🤖 AI-Generated Summaries")
    
    if not st.session_state.summaries:
        st.warning("⚠️ No summaries available. Click 'Generate Summaries' in the sidebar.")
        return
    
    # Filter summaries
    search_summary = st.text_input("🔍 Search summaries", "")
    
    filtered_summaries = st.session_state.summaries
    if search_summary:
        filtered_summaries = [s for s in st.session_state.summaries if search_summary.lower() in s['topic'].lower()]
    
    # Display summaries
    for i, summary in enumerate(filtered_summaries):
        st.markdown("---")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.markdown(f"### #{i+1}: {summary['topic']}")
        
        with col2:
            st.metric("Articles", summary['article_count'])
            st.metric("Score", f"{summary['trending_score']:.2f}")
        
        # Summary content
        st.markdown("#### 📝 Summary")
        st.info(summary['summary'])
        
        # Insights
        if summary.get('insights'):
            st.markdown("#### 💡 Key Insights")
            for insight in summary['insights']:
                st.markdown(f"- {insight}")
        
        # Metadata
        col3, col4 = st.columns(2)
        
        with col3:
            st.caption(f"**Sources:** {', '.join(summary['sources'][:5])}")
        
        with col4:
            st.caption(f"**Categories:** {', '.join(summary['categories'][:3])}")
        
        st.caption(f"*Generated at: {summary.get('generated_at', 'Unknown')}*")

def show_analytics():
    """Display analytics and insights."""
    st.header("📈 Analytics & Insights")
    
    if not st.session_state.topics:
        st.warning("⚠️ No data available. Click 'Refresh Topics' in the sidebar.")
        return
    
    # Topic trends
    st.subheader("📊 Topic Trends")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Trending score distribution
        scores = [topic['trending_score'] for topic in st.session_state.topics]
        fig = px.histogram(
            x=scores,
            nbins=10,
            title="Trending Score Distribution",
            labels={'x': 'Trending Score', 'y': 'Number of Topics'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Article count distribution
        article_counts = [topic['article_count'] for topic in st.session_state.topics]
        fig = px.histogram(
            x=article_counts,
            nbins=10,
            title="Article Count Distribution",
            labels={'x': 'Articles per Topic', 'y': 'Number of Topics'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Source analysis
    if st.session_state.analysis.get('source_diversity'):
        st.subheader("🔍 Source Analysis")
        
        source_dist = st.session_state.analysis['source_diversity'].get('source_distribution', {})
        
        if source_dist:
            fig = px.bar(
                x=list(source_dist.keys()),
                y=list(source_dist.values()),
                title="Top News Sources",
                labels={'x': 'Source', 'y': 'Mentions'}
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Keyword analysis
    if st.session_state.analysis.get('keyword_analysis'):
        st.subheader("🔑 Top Keywords")
        
        keywords = st.session_state.analysis['keyword_analysis']
        
        if keywords:
            fig = px.bar(
                x=list(keywords.keys())[:15],
                y=list(keywords.values())[:15],
                title="Top 15 Keywords",
                labels={'x': 'Keyword', 'y': 'Frequency'}
            )
            fig.update_xaxes(tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)

def show_settings():
    """Display settings."""
    # Reload config to show latest settings
    import importlib
    importlib.reload(config)
    
    st.header("⚙️ Settings")
    
    st.subheader("API Configuration")
    
    if config.GROQ_API_KEY and config.GROQ_API_KEY != 'your_groq_api_key_here':
        st.success("✅ Groq API key is configured")
        st.caption(f"Model: {config.GROQ_MODEL}")
    else:
        st.error("❌ Groq API key is not configured")
        st.info("💡 Please set GROQ_API_KEY in your .env file")
    
    # Cache management
    st.markdown("---")
    st.subheader("Cache Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🗑️ Clear All Cache", width='stretch'):
            init_components.clear()
            st.session_state.summaries = []
            st.success("✅ Cache cleared successfully!")
            st.rerun()
    
    with col2:
        if st.button("🔄 Reload Config", width='stretch'):
            importlib.reload(config)
            init_components.clear()
            st.success("✅ Configuration reloaded!")
            st.rerun()
    
    st.markdown("---")
    
    st.subheader("Application Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Max Articles per Topic", config.MAX_ARTICLES_PER_TOPIC)
        st.metric("Output Directory", config.OUTPUT_DIR)
    
    with col2:
        st.metric("News Sources", len(config.NEWS_SOURCES))
        st.metric("Categories", len(config.TOPIC_CATEGORIES))
    
    st.markdown("---")
    
    st.subheader("Export Data")
    
    if st.button("💾 Export Topics to JSON"):
        if st.session_state.topics:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"trending_topics_{timestamp}.json"
            
            data = {
                'timestamp': datetime.now().isoformat(),
                'topics': st.session_state.topics
            }
            
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2)
            
            st.success(f"✅ Data exported to {filename}")
            st.download_button("📥 Download", json.dumps(data, indent=2), filename=filename, mime="application/json")
        else:
            st.warning("⚠️ No data to export")

if __name__ == "__main__":
    main()

