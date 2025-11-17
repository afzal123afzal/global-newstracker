#!/usr/bin/env python3
"""
Example usage script for Global News Topic Tracker
"""

from main import NewsTracker
import time

def main():
    """Example usage of the Global News Topic Tracker."""
    print("🌍 Global News Topic Tracker - Example Usage")
    print("=" * 50)
    
    # Initialize tracker
    tracker = NewsTracker()
    
    # Example 1: Track trending topics
    print("\n1. Tracking trending topics...")
    topics = tracker.track_trending_topics(save_to_file=True)
    
    if not topics:
        print("No trending topics found. Check your internet connection.")
        return
    
    # Example 2: Generate summaries (if Groq API is configured)
    if tracker.summarizer:
        print("\n2. Generating AI summaries...")
        summaries = tracker.summarize_topics(topics)
        
        # Example 3: Generate comprehensive report
        print("\n3. Generating comprehensive report...")
        report = tracker.generate_report(summaries)
    else:
        print("\n2. Groq API not configured. Skipping AI summaries.")
        print("   Please set GROQ_API_KEY in your .env file to enable AI features.")
    
    print("\n✅ Example completed successfully!")
    print("\nCheck the 'outputs' directory for saved results.")

if __name__ == '__main__':
    main()





