import logging
from typing import List, Dict, Tuple
from collections import Counter, defaultdict
from datetime import datetime, timedelta
import re
from textblob import TextBlob
import json

logger = logging.getLogger(__name__)

class TopicAnalyzer:
    """Advanced topic analysis and trending detection."""
    
    def __init__(self):
        self.topic_history = defaultdict(list)
        self.keyword_frequency = Counter()
        self.category_trends = defaultdict(list)
    
    def analyze_trending_patterns(self, topics: List[Dict]) -> Dict:
        """Analyze patterns in trending topics."""
        analysis = {
            'trending_velocity': self._calculate_trending_velocity(topics),
            'category_distribution': self._analyze_category_distribution(topics),
            'keyword_analysis': self._analyze_keywords(topics),
            'source_diversity': self._analyze_source_diversity(topics),
            'temporal_patterns': self._analyze_temporal_patterns(topics),
            'sentiment_analysis': self._analyze_sentiment(topics)
        }
        
        return analysis
    
    def detect_emerging_topics(self, current_topics: List[Dict], historical_data: List[Dict] = None) -> List[Dict]:
        """Detect emerging topics that are gaining momentum."""
        emerging_topics = []
        
        for topic in current_topics:
            topic_key = self._normalize_topic_key(topic['topic'])
            
            # Check if topic is new or gaining momentum
            if topic_key not in self.topic_history:
                # New topic
                emerging_topics.append({
                    'topic': topic['topic'],
                    'type': 'new',
                    'momentum_score': topic['trending_score'],
                    'growth_rate': float('inf')  # New topics have infinite growth
                })
            else:
                # Check growth rate
                historical_scores = self.topic_history[topic_key]
                if len(historical_scores) >= 2:
                    recent_score = topic['trending_score']
                    previous_score = historical_scores[-1]
                    growth_rate = (recent_score - previous_score) / previous_score if previous_score > 0 else 0
                    
                    if growth_rate > 0.5:  # 50% growth threshold
                        emerging_topics.append({
                            'topic': topic['topic'],
                            'type': 'growing',
                            'momentum_score': topic['trending_score'],
                            'growth_rate': growth_rate
                        })
        
        # Sort by momentum score
        emerging_topics.sort(key=lambda x: x['momentum_score'], reverse=True)
        
        return emerging_topics[:5]  # Top 5 emerging topics
    
    def predict_topic_trajectory(self, topic_data: Dict) -> Dict:
        """Predict the future trajectory of a topic."""
        topic_key = self._normalize_topic_key(topic_data['topic'])
        historical_scores = self.topic_history.get(topic_key, [])
        
        if len(historical_scores) < 3:
            return {
                'prediction': 'insufficient_data',
                'confidence': 0.0,
                'trajectory': 'unknown'
            }
        
        # Simple linear trend analysis
        recent_scores = historical_scores[-5:]  # Last 5 data points
        trend = self._calculate_trend(recent_scores)
        
        # Predict next score
        predicted_score = recent_scores[-1] + trend
        
        # Determine trajectory
        if trend > 0.1:
            trajectory = 'rising'
            confidence = min(abs(trend) * 10, 1.0)
        elif trend < -0.1:
            trajectory = 'declining'
            confidence = min(abs(trend) * 10, 1.0)
        else:
            trajectory = 'stable'
            confidence = 0.5
        
        return {
            'prediction': 'sufficient_data',
            'confidence': confidence,
            'trajectory': trajectory,
            'predicted_score': predicted_score,
            'trend': trend
        }
    
    def generate_topic_insights(self, topics: List[Dict]) -> List[str]:
        """Generate high-level insights about trending topics."""
        insights = []
        
        # Analyze overall trends
        total_topics = len(topics)
        avg_score = sum(topic['trending_score'] for topic in topics) / total_topics if total_topics > 0 else 0
        
        insights.append(f"Currently tracking {total_topics} trending topics with average score of {avg_score:.2f}")
        
        # Category insights
        category_counts = Counter()
        for topic in topics:
            for category in topic.get('categories', []):
                category_counts[category] += 1
        
        if category_counts:
            top_category = category_counts.most_common(1)[0]
            insights.append(f"Most active category: {top_category[0]} with {top_category[1]} topics")
        
        # Source diversity insights
        all_sources = set()
        for topic in topics:
            all_sources.update(topic.get('sources', []))
        
        insights.append(f"News coverage spans {len(all_sources)} different sources")
        
        # Keyword insights
        common_keywords = self._get_common_keywords(topics)
        if common_keywords:
            insights.append(f"Common themes: {', '.join(common_keywords[:3])}")
        
        return insights
    
    def update_topic_history(self, topics: List[Dict]):
        """Update historical data for trend analysis."""
        timestamp = datetime.now()
        
        for topic in topics:
            topic_key = self._normalize_topic_key(topic['topic'])
            self.topic_history[topic_key].append({
                'timestamp': timestamp,
                'score': topic['trending_score'],
                'article_count': topic['article_count']
            })
            
            # Keep only last 24 hours of data
            cutoff_time = timestamp - timedelta(hours=24)
            self.topic_history[topic_key] = [
                entry for entry in self.topic_history[topic_key]
                if entry['timestamp'] > cutoff_time
            ]
    
    def _calculate_trending_velocity(self, topics: List[Dict]) -> float:
        """Calculate the overall velocity of trending topics."""
        if not topics:
            return 0.0
        
        total_score = sum(topic['trending_score'] for topic in topics)
        avg_score = total_score / len(topics)
        
        # Normalize velocity (0-1 scale)
        max_possible_score = len(topics) * 10  # Assuming max score per topic is 10
        velocity = avg_score / max_possible_score if max_possible_score > 0 else 0
        
        return min(velocity, 1.0)
    
    def _analyze_category_distribution(self, topics: List[Dict]) -> Dict[str, int]:
        """Analyze distribution of topics across categories."""
        category_counts = Counter()
        
        for topic in topics:
            for category in topic.get('categories', []):
                category_counts[category] += 1
        
        return dict(category_counts)
    
    def _analyze_keywords(self, topics: List[Dict]) -> Dict[str, int]:
        """Extract and analyze keywords from topics."""
        keyword_counts = Counter()
        
        for topic in topics:
            # Extract keywords from topic title
            words = re.findall(r'\b[a-zA-Z]{3,}\b', topic['topic'].lower())
            
            # Filter out common stop words
            stop_words = {'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'had', 'her', 'was', 'one', 'our', 'out', 'day', 'get', 'has', 'him', 'his', 'how', 'its', 'may', 'new', 'now', 'old', 'see', 'two', 'way', 'who', 'boy', 'did', 'man', 'men', 'put', 'say', 'she', 'too', 'use'}
            keywords = [word for word in words if word not in stop_words]
            
            keyword_counts.update(keywords)
        
        return dict(keyword_counts.most_common(20))  # Top 20 keywords
    
    def _analyze_source_diversity(self, topics: List[Dict]) -> Dict:
        """Analyze diversity of news sources."""
        all_sources = set()
        source_counts = Counter()
        
        for topic in topics:
            sources = topic.get('sources', [])
            all_sources.update(sources)
            source_counts.update(sources)
        
        return {
            'total_sources': len(all_sources),
            'source_distribution': dict(source_counts.most_common(10)),
            'diversity_score': len(all_sources) / len(topics) if topics else 0
        }
    
    def _analyze_temporal_patterns(self, topics: List[Dict]) -> Dict:
        """Analyze temporal patterns in trending topics."""
        # This would require historical data, so we'll return basic info
        return {
            'current_timestamp': datetime.now().isoformat(),
            'topics_analyzed': len(topics),
            'analysis_type': 'current_snapshot'
        }
    
    def _analyze_sentiment(self, topics: List[Dict]) -> Dict:
        """Analyze sentiment of trending topics."""
        sentiments = []
        
        for topic in topics:
            try:
                blob = TextBlob(topic['topic'])
                sentiment_score = blob.sentiment.polarity
                sentiments.append(sentiment_score)
            except:
                sentiments.append(0.0)  # Neutral if analysis fails
        
        if sentiments:
            avg_sentiment = sum(sentiments) / len(sentiments)
            positive_count = sum(1 for s in sentiments if s > 0.1)
            negative_count = sum(1 for s in sentiments if s < -0.1)
            neutral_count = len(sentiments) - positive_count - negative_count
            
            return {
                'average_sentiment': avg_sentiment,
                'positive_topics': positive_count,
                'negative_topics': negative_count,
                'neutral_topics': neutral_count,
                'sentiment_distribution': {
                    'positive': positive_count / len(sentiments),
                    'negative': negative_count / len(sentiments),
                    'neutral': neutral_count / len(sentiments)
                }
            }
        
        return {'average_sentiment': 0.0, 'positive_topics': 0, 'negative_topics': 0, 'neutral_topics': 0}
    
    def _normalize_topic_key(self, topic: str) -> str:
        """Normalize topic string for consistent comparison."""
        # Remove common words and normalize
        normalized = re.sub(r'\b(the|and|for|are|but|not|you|all|can|had|her|was|one|our|out|day|get|has|him|his|how|its|may|new|now|old|see|two|way|who)\b', '', topic.lower())
        normalized = re.sub(r'[^\w\s]', '', normalized)
        normalized = re.sub(r'\s+', ' ', normalized).strip()
        
        return normalized[:50]  # Limit length
    
    def _calculate_trend(self, scores: List[float]) -> float:
        """Calculate linear trend from a list of scores."""
        if len(scores) < 2:
            return 0.0
        
        # Simple linear regression slope
        n = len(scores)
        x_values = list(range(n))
        
        sum_x = sum(x_values)
        sum_y = sum(scores)
        sum_xy = sum(x * y for x, y in zip(x_values, scores))
        sum_x2 = sum(x * x for x in x_values)
        
        slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x * sum_x)
        
        return slope
    
    def _get_common_keywords(self, topics: List[Dict]) -> List[str]:
        """Get most common keywords across all topics."""
        keyword_counts = self._analyze_keywords(topics)
        return [keyword for keyword, count in keyword_counts.items() if count > 1]





