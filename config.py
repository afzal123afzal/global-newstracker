import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Groq API Configuration
GROQ_API_KEY = os.getenv('GROQ_API_KEY')

# News Configuration
NEWS_SOURCES = [
    'https://news.google.com/rss',
    'https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en',
    'https://news.google.com/rss?hl=en-GB&gl=GB&ceid=GB:en',
    'https://news.google.com/rss?hl=en-CA&gl=CA&ceid=CA:en',
]

# Topic Categories
TOPIC_CATEGORIES = [
    'world', 'business', 'technology', 'health', 'science', 
    'sports', 'entertainment', 'politics', 'environment'
]

# Scraping Configuration
SCRAPE_INTERVAL = 300  # 5 minutes in seconds
MAX_ARTICLES_PER_TOPIC = 10
MAX_SUMMARY_LENGTH = 500

# LLM Configuration
GROQ_MODEL = 'llama-3.1-8b-instant'  # or 'llama3-8b-8192', 'mixtral-8x7b-32768'
TEMPERATURE = 0.7
MAX_TOKENS = 1000

# Output Configuration
OUTPUT_FORMAT = 'rich'  # 'rich', 'json', 'text'
SAVE_TO_FILE = True
OUTPUT_DIR = 'outputs'
