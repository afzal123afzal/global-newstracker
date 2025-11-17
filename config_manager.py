# Global News Topic Tracker - Configuration Management

import os
import json
from typing import Dict, List, Any
from pathlib import Path

class ConfigManager:
    """Manages configuration settings for the Global News Topic Tracker."""
    
    def __init__(self, config_file: str = 'config.json'):
        self.config_file = Path(config_file)
        self.default_config = self._get_default_config()
        self.config = self._load_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration settings."""
        return {
            'groq': {
                'api_key': os.getenv('GROQ_API_KEY', ''),
                'model': 'llama-3.1-8b-instant',
                'temperature': 0.7,
                'max_tokens': 1000
            },
            'news': {
                'sources': [
                    'https://news.google.com/rss',
                    'https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en',
                    'https://news.google.com/rss?hl=en-GB&gl=GB&ceid=GB:en',
                    'https://news.google.com/rss?hl=en-CA&gl=CA&ceid=CA:en'
                ],
                'max_articles_per_topic': 10,
                'scrape_interval': 300,
                'timeout': 15
            },
            'analysis': {
                'max_summary_length': 500,
                'trending_threshold': 2,
                'growth_threshold': 0.5,
                'history_retention_hours': 24
            },
            'output': {
                'format': 'rich',
                'save_to_file': True,
                'output_dir': 'outputs',
                'log_level': 'INFO'
            },
            'categories': [
                'world', 'business', 'technology', 'health', 'science',
                'sports', 'entertainment', 'politics', 'environment'
            ]
        }
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file or use defaults."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    file_config = json.load(f)
                # Merge with defaults
                config = self.default_config.copy()
                self._deep_update(config, file_config)
                return config
            except Exception as e:
                print(f"Warning: Could not load config file: {e}")
                return self.default_config
        else:
            return self.default_config
    
    def _deep_update(self, base_dict: Dict, update_dict: Dict):
        """Deep update dictionary."""
        for key, value in update_dict.items():
            if key in base_dict and isinstance(base_dict[key], dict) and isinstance(value, dict):
                self._deep_update(base_dict[key], value)
            else:
                base_dict[key] = value
    
    def save_config(self):
        """Save current configuration to file."""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving config: {e}")
            return False
    
    def get(self, key_path: str, default=None):
        """Get configuration value using dot notation (e.g., 'groq.model')."""
        keys = key_path.split('.')
        value = self.config
        
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key_path: str, value: Any):
        """Set configuration value using dot notation."""
        keys = key_path.split('.')
        config = self.config
        
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]
        
        config[keys[-1]] = value
    
    def validate_config(self) -> List[str]:
        """Validate configuration and return list of issues."""
        issues = []
        
        # Check Groq API key
        if not self.get('groq.api_key'):
            issues.append("Groq API key is not configured")
        
        # Check news sources
        sources = self.get('news.sources', [])
        if not sources:
            issues.append("No news sources configured")
        
        # Check output directory
        output_dir = self.get('output.output_dir', 'outputs')
        if not os.path.exists(output_dir):
            try:
                os.makedirs(output_dir, exist_ok=True)
            except Exception as e:
                issues.append(f"Cannot create output directory: {e}")
        
        return issues
    
    def get_news_sources(self) -> List[str]:
        """Get configured news sources."""
        return self.get('news.sources', [])
    
    def get_groq_config(self) -> Dict[str, Any]:
        """Get Groq configuration."""
        return self.get('groq', {})
    
    def get_analysis_config(self) -> Dict[str, Any]:
        """Get analysis configuration."""
        return self.get('analysis', {})
    
    def get_output_config(self) -> Dict[str, Any]:
        """Get output configuration."""
        return self.get('output', {})
    
    def update_groq_api_key(self, api_key: str):
        """Update Groq API key."""
        self.set('groq.api_key', api_key)
        self.save_config()
    
    def add_news_source(self, source: str):
        """Add a new news source."""
        sources = self.get('news.sources', [])
        if source not in sources:
            sources.append(source)
            self.set('news.sources', sources)
            self.save_config()
    
    def remove_news_source(self, source: str):
        """Remove a news source."""
        sources = self.get('news.sources', [])
        if source in sources:
            sources.remove(source)
            self.set('news.sources', sources)
            self.save_config()
    
    def get_categories(self) -> List[str]:
        """Get configured categories."""
        return self.get('categories', [])

# Global config instance
config_manager = ConfigManager()

# Convenience functions
def get_config(key_path: str, default=None):
    """Get configuration value."""
    return config_manager.get(key_path, default)

def set_config(key_path: str, value: Any):
    """Set configuration value."""
    config_manager.set(key_path, value)

def save_config():
    """Save configuration."""
    return config_manager.save_config()

def validate_config():
    """Validate configuration."""
    return config_manager.validate_config()
