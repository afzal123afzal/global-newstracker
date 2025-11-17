import requests
import feedparser
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import time
import logging
from urllib.parse import urljoin, urlparse
import re

logger = logging.getLogger(__name__)

class GoogleNewsScraper:
    """Scraper for Google News RSS feeds and web content."""
    
    def __init__(self, max_articles_per_topic: int = 10):
        self.max_articles_per_topic = max_articles_per_topic
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def fetch_rss_feed(self, rss_url: str) -> List[Dict]:
        """Fetch and parse RSS feed from Google News."""
        try:
            logger.info(f"Fetching RSS feed: {rss_url}")
            response = self.session.get(rss_url, timeout=10)
            response.raise_for_status()
            
            feed = feedparser.parse(response.content)
            articles = []
            
            for entry in feed.entries[:self.max_articles_per_topic]:
                article = {
                    'title': entry.get('title', ''),
                    'link': entry.get('link', ''),
                    'published': entry.get('published', ''),
                    'summary': entry.get('summary', ''),
                    'source': self._extract_source(entry.get('link', '')),
                    'category': self._extract_category(rss_url)
                }
                articles.append(article)
            
            logger.info(f"Fetched {len(articles)} articles from {rss_url}")
            return articles
            
        except Exception as e:
            logger.error(f"Error fetching RSS feed {rss_url}: {str(e)}")
            return []
    
    def scrape_article_content(self, article_url: str) -> Optional[str]:
        """Scrape full article content from URL."""
        try:
            response = self.session.get(article_url, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Try to find main content
            content_selectors = [
                'article',
                '.article-content',
                '.post-content',
                '.entry-content',
                '.story-body',
                '.article-body',
                'main',
                '.content'
            ]
            
            content = None
            for selector in content_selectors:
                content_elem = soup.select_one(selector)
                if content_elem:
                    content = content_elem.get_text(strip=True)
                    break
            
            if not content:
                # Fallback to body text
                content = soup.get_text(strip=True)
            
            # Clean up content
            content = re.sub(r'\s+', ' ', content)
            content = content[:2000]  # Limit content length
            
            return content
            
        except Exception as e:
            logger.error(f"Error scraping article content from {article_url}: {str(e)}")
            return None
    
    def get_trending_topics(self, sources: List[str]) -> List[Dict]:
        """Get trending topics from multiple news sources."""
        all_articles = []
        
        for source in sources:
            articles = self.fetch_rss_feed(source)
            all_articles.extend(articles)
            time.sleep(1)  # Be respectful to servers
        
        # Group articles by topic similarity
        topics = self._group_articles_by_topic(all_articles)
        
        # Sort by frequency and recency
        trending_topics = self._rank_topics(topics)
        
        return trending_topics
    
    def _extract_source(self, url: str) -> str:
        """Extract source name from URL."""
        try:
            domain = urlparse(url).netloc
            return domain.replace('www.', '').split('.')[0]
        except:
            return 'unknown'
    
    def _extract_category(self, rss_url: str) -> str:
        """Extract category from RSS URL."""
        if 'world' in rss_url.lower():
            return 'world'
        elif 'business' in rss_url.lower():
            return 'business'
        elif 'technology' in rss_url.lower():
            return 'technology'
        elif 'health' in rss_url.lower():
            return 'health'
        elif 'science' in rss_url.lower():
            return 'science'
        elif 'sports' in rss_url.lower():
            return 'sports'
        elif 'entertainment' in rss_url.lower():
            return 'entertainment'
        else:
            return 'general'
    
    def _group_articles_by_topic(self, articles: List[Dict]) -> Dict[str, List[Dict]]:
        """Group articles by topic similarity."""
        topics = {}
        
        for article in articles:
            # Simple keyword-based grouping
            title_words = set(article['title'].lower().split())
            
            # Find similar topics
            matched_topic = None
            for topic_key, topic_articles in topics.items():
                topic_words = set(topic_key.lower().split())
                # Check for word overlap
                overlap = len(title_words.intersection(topic_words))
                if overlap >= 2:  # At least 2 common words
                    matched_topic = topic_key
                    break
            
            if matched_topic:
                topics[matched_topic].append(article)
            else:
                # Create new topic based on title
                topic_key = article['title'][:50]  # Use first 50 chars as topic key
                topics[topic_key] = [article]
        
        return topics
    
    def _rank_topics(self, topics: Dict[str, List[Dict]]) -> List[Dict]:
        """Rank topics by trending score."""
        ranked_topics = []
        
        for topic_key, articles in topics.items():
            if len(articles) < 2:  # Skip topics with only one article
                continue
            
            # Calculate trending score
            score = len(articles)  # More articles = higher score
            
            # Add recency bonus
            recent_articles = 0
            cutoff_time = datetime.now() - timedelta(hours=24)
            
            for article in articles:
                try:
                    pub_time = datetime.strptime(article['published'], '%a, %d %b %Y %H:%M:%S %Z')
                    if pub_time > cutoff_time:
                        recent_articles += 1
                except:
                    pass
            
            score += recent_articles * 0.5  # Bonus for recent articles
            
            topic_data = {
                'topic': topic_key,
                'articles': articles,
                'article_count': len(articles),
                'trending_score': score,
                'sources': list(set(article['source'] for article in articles)),
                'categories': list(set(article['category'] for article in articles))
            }
            
            ranked_topics.append(topic_data)
        
        # Sort by trending score
        ranked_topics.sort(key=lambda x: x['trending_score'], reverse=True)
        
        return ranked_topics[:10]  # Return top 10 trending topics





