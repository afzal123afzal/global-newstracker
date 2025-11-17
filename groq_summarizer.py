import os
import logging
from typing import List, Dict, Optional
from groq import Groq
import json
from datetime import datetime
import time

logger = logging.getLogger(__name__)

class GroqSummarizer:
    """LLM-powered summarization using Groq API."""
    
    def __init__(self, api_key: str, model: str = 'llama-3.1-8b-instant'):
        self.client = Groq(api_key=api_key)
        self.model = model
        self.temperature = 0.7
        self.max_tokens = 1000
        # Rate limiting: Groq free tier has 6000 TPM limit
        self.request_delay = 2  # seconds between requests
        self.max_retries = 3
    
    def summarize_topic(self, topic_data: Dict) -> Dict:
        """Generate AI summary for a trending topic."""
        for attempt in range(self.max_retries):
            try:
                # Prepare articles text (reduced to avoid token limits)
                articles_text = self._prepare_articles_text(topic_data['articles'])
                
                # Create prompt for summarization
                prompt = self._create_summarization_prompt(
                    topic_data['topic'],
                    articles_text,
                    topic_data['sources'],
                    topic_data['categories']
                )
                
                # Generate summary using Groq with retry logic
                response = self._make_api_request([
                    {
                        "role": "system",
                        "content": "You are a professional news analyst who creates concise, informative summaries of trending topics. Focus on key facts, implications, and context."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ], self.max_tokens)
                
                if response is None:
                    if attempt < self.max_retries - 1:
                        wait_time = (attempt + 1) * self.request_delay * 2
                        logger.warning(f"Retrying in {wait_time}s...")
                        time.sleep(wait_time)
                        continue
                    else:
                        raise Exception("Failed after all retries")
                
                summary = response.choices[0].message.content
                
                # Generate additional insights (with delay to avoid rate limits)
                time.sleep(self.request_delay)
                insights = self._generate_insights(topic_data, summary)
                
                return {
                    'topic': topic_data['topic'],
                    'summary': summary,
                    'insights': insights,
                    'article_count': topic_data['article_count'],
                    'sources': topic_data['sources'],
                    'categories': topic_data['categories'],
                    'trending_score': topic_data['trending_score'],
                    'generated_at': datetime.now().isoformat()
                }
                
            except Exception as e:
                error_str = str(e)
                logger.error(f"Error generating summary for topic '{topic_data['topic'][:50]}': {error_str}")
                
                # Check if it's a rate limit error
                if 'rate_limit' in error_str.lower() or '429' in error_str or '413' in error_str:
                    if attempt < self.max_retries - 1:
                        # Extract wait time from error if available
                        wait_time = self._extract_wait_time(error_str) or ((attempt + 1) * 5)
                        logger.warning(f"Rate limit hit. Waiting {wait_time}s before retry...")
                        time.sleep(wait_time)
                        continue
                
                # Return error summary on final attempt
                return {
                    'topic': topic_data['topic'],
                    'summary': f"Error: {error_str[:200]}",
                    'insights': [],
                    'article_count': topic_data['article_count'],
                    'sources': topic_data['sources'],
                    'categories': topic_data['categories'],
                    'trending_score': topic_data['trending_score'],
                    'generated_at': datetime.now().isoformat()
                }
        
        # Should not reach here, but just in case
        return {
            'topic': topic_data['topic'],
            'summary': "Failed to generate summary after multiple attempts",
            'insights': [],
            'article_count': topic_data['article_count'],
            'sources': topic_data['sources'],
            'categories': topic_data['categories'],
            'trending_score': topic_data['trending_score'],
            'generated_at': datetime.now().isoformat()
        }
    
    def _make_api_request(self, messages: List[Dict], max_tokens: int, retries: int = 3):
        """Make API request with error handling and retry logic."""
        for attempt in range(retries):
            try:
                response = self.client.chat.completions.create(
                    messages=messages,
                    model=self.model,
                    temperature=self.temperature,
                    max_tokens=max_tokens
                )
                return response
            except Exception as e:
                error_str = str(e)
                if 'rate_limit' in error_str.lower() or '429' in error_str or '413' in error_str:
                    if attempt < retries - 1:
                        wait_time = self._extract_wait_time(error_str) or ((attempt + 1) * 5)
                        logger.warning(f"Rate limit error, waiting {wait_time}s...")
                        time.sleep(wait_time)
                        continue
                raise e
        return None
    
    def _extract_wait_time(self, error_str: str) -> Optional[float]:
        """Extract wait time from error message."""
        try:
            import re
            # Look for patterns like "try again in 29.15s"
            match = re.search(r'try again in ([\d.]+)s', error_str.lower())
            if match:
                return float(match.group(1)) + 1  # Add 1 second buffer
        except:
            pass
        return None
    
    def summarize_multiple_topics(self, topics: List[Dict]) -> List[Dict]:
        """Generate summaries for multiple trending topics with rate limiting."""
        summaries = []
        
        for i, topic_data in enumerate(topics):
            # Add delay between requests to avoid rate limits
            if i > 0:
                time.sleep(self.request_delay)
            
            summary = self.summarize_topic(topic_data)
            summaries.append(summary)
        
        return summaries
    
    def generate_trending_report(self, summaries: List[Dict]) -> str:
        """Generate a comprehensive trending topics report."""
        try:
            # Prepare report data
            report_data = {
                'total_topics': len(summaries),
                'top_topics': summaries[:5],
                'categories': self._get_category_breakdown(summaries),
                'generated_at': datetime.now().isoformat()
            }
            
            prompt = f"""
            Create a comprehensive trending topics report based on the following data:
            
            Total Topics Analyzed: {report_data['total_topics']}
            Top 5 Topics: {json.dumps(report_data['top_topics'], indent=2)}
            Category Breakdown: {json.dumps(report_data['categories'], indent=2)}
            
            Please create a professional report that includes:
            1. Executive summary of current trending topics
            2. Key themes and patterns
            3. Category analysis
            4. Notable insights
            5. Recommendations for further monitoring
            
            Format the report in a clear, structured manner suitable for business or academic use.
            """
            
            response = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are a senior news analyst creating executive reports on trending topics. Write professionally and insightfully."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model=self.model,
                temperature=0.5,  # Lower temperature for more consistent reports
                max_tokens=2000
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Error generating trending report: {str(e)}")
            return f"Error generating report: {str(e)}"
    
    def _prepare_articles_text(self, articles: List[Dict]) -> str:
        """Prepare articles text for summarization (reduced to avoid token limits)."""
        articles_text = ""
        
        # Reduce to 3 articles max to stay within token limits
        for i, article in enumerate(articles[:3], 1):
            title = article['title'][:150]  # Limit title length
            articles_text += f"Article {i}: {title}\n"
            if article.get('summary'):
                # Limit summary to 200 chars to reduce token usage
                summary = article['summary'][:200]
                articles_text += f"Summary: {summary}...\n"
            articles_text += f"Source: {article['source']}\n\n"
        
        return articles_text
    
    def _create_summarization_prompt(self, topic: str, articles_text: str, sources: List[str], categories: List[str]) -> str:
        """Create prompt for topic summarization (concise to reduce token usage)."""
        # Truncate topic if too long
        topic_short = topic[:100] if len(topic) > 100 else topic
        sources_short = ', '.join(sources[:3])  # Limit sources
        categories_short = ', '.join(categories[:2])  # Limit categories
        
        return f"""Summarize this trending topic in 2-3 sentences:

Topic: {topic_short}
Sources: {sources_short}
Category: {categories_short}

Articles:
{articles_text}

Provide: 1) Brief summary, 2) Key facts, 3) Why it's trending. Be concise."""
    
    def _generate_insights(self, topic_data: Dict, summary: str) -> List[str]:
        """Generate additional insights about the topic (simplified to reduce tokens)."""
        try:
            # Truncate inputs to reduce token usage
            topic_short = topic_data['topic'][:80]
            summary_short = summary[:300]
            
            prompt = f"""Generate 3 key insights:

Topic: {topic_short}
Summary: {summary_short}

Provide 3 concise bullet points on: why trending, implications, what to watch."""
            
            response = self._make_api_request([
                {
                    "role": "system",
                    "content": "Provide concise insights. Format as bullet points."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ], max_tokens=300)  # Reduced from 500
            
            if response is None:
                return []
            
            insights_text = response.choices[0].message.content
            # Split into individual insights
            insights = [insight.strip() for insight in insights_text.split('\n') if insight.strip() and len(insight.strip()) > 10]
            return insights[:3]  # Limit to 3 insights
            
        except Exception as e:
            logger.error(f"Error generating insights: {str(e)}")
            return []  # Return empty list instead of error message
    
    def _get_category_breakdown(self, summaries: List[Dict]) -> Dict[str, int]:
        """Get breakdown of topics by category."""
        category_count = {}
        
        for summary in summaries:
            for category in summary.get('categories', []):
                category_count[category] = category_count.get(category, 0) + 1
        
        return category_count
