#!/usr/bin/env python3
"""
Global News Topic Tracker - Main Application
Scrapes Google News and summarizes trending topics using Groq LLM
"""

import click
import logging
import json
import os
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich import print as rprint

from news_scraper import GoogleNewsScraper
from groq_summarizer import GroqSummarizer
from topic_analyzer import TopicAnalyzer
import config

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

console = Console()

class NewsTracker:
    """Main application class for Global News Topic Tracker."""
    
    def __init__(self):
        self.scraper = GoogleNewsScraper(config.MAX_ARTICLES_PER_TOPIC)
        self.analyzer = TopicAnalyzer()
        
        # Initialize Groq summarizer if API key is available
        if config.GROQ_API_KEY and config.GROQ_API_KEY != 'your_groq_api_key_here':
            self.summarizer = GroqSummarizer(config.GROQ_API_KEY, config.GROQ_MODEL)
        else:
            console.print("[red]Warning: Groq API key not found. Please set GROQ_API_KEY in your .env file.[/red]")
            self.summarizer = None
    
    def track_trending_topics(self, save_to_file: bool = True) -> list:
        """Track and analyze trending topics."""
        console.print("\n[bold blue]🔍 Tracking Global Trending Topics...[/bold blue]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Fetching news feeds...", total=None)
            
            # Fetch trending topics
            trending_topics = self.scraper.get_trending_topics(config.NEWS_SOURCES)
            progress.update(task, description="Analyzing topics...")
            
            # Analyze patterns
            analysis = self.analyzer.analyze_trending_patterns(trending_topics)
            progress.update(task, description="Updating history...")
            
            # Update topic history
            self.analyzer.update_topic_history(trending_topics)
            progress.update(task, description="Complete!")
        
        # Display results
        self._display_trending_topics(trending_topics, analysis)
        
        # Save to file if requested
        if save_to_file and config.SAVE_TO_FILE:
            self._save_results(trending_topics, analysis, 'trending_topics')
        
        return trending_topics
    
    def summarize_topics(self, topics: list = None) -> list:
        """Generate AI summaries for trending topics."""
        if not self.summarizer:
            console.print("[red]Error: Groq API key not configured. Cannot generate summaries.[/red]")
            return []
        
        if not topics:
            console.print("[yellow]No topics provided. Fetching trending topics first...[/yellow]")
            topics = self.track_trending_topics(save_to_file=False)
        
        console.print("\n[bold green]🤖 Generating AI Summaries...[/bold green]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Generating summaries...", total=len(topics))
            
            summaries = self.summarizer.summarize_multiple_topics(topics)
            progress.update(task, completed=len(topics))
        
        # Display summaries
        self._display_summaries(summaries)
        
        # Save summaries
        if config.SAVE_TO_FILE:
            self._save_results(summaries, None, 'topic_summaries')
        
        return summaries
    
    def generate_report(self, summaries: list = None) -> str:
        """Generate comprehensive trending topics report."""
        if not self.summarizer:
            console.print("[red]Error: Groq API key not configured. Cannot generate report.[/red]")
            return ""
        
        if not summaries:
            console.print("[yellow]No summaries provided. Generating summaries first...[/yellow]")
            summaries = self.summarize_topics()
        
        console.print("\n[bold magenta]📊 Generating Comprehensive Report...[/bold magenta]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Creating report...", total=None)
            
            report = self.summarizer.generate_trending_report(summaries)
            progress.update(task, description="Complete!")
        
        # Display report
        self._display_report(report)
        
        # Save report
        if config.SAVE_TO_FILE:
            self._save_report(report)
        
        return report
    
    def monitor_continuously(self, interval_minutes: int = 5):
        """Monitor trending topics continuously."""
        console.print(f"\n[bold cyan]🔄 Starting Continuous Monitoring (every {interval_minutes} minutes)[/bold cyan]")
        console.print("[yellow]Press Ctrl+C to stop monitoring[/yellow]")
        
        try:
            import schedule
            import time
            
            def monitoring_job():
                console.print(f"\n[dim]{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]")
                topics = self.track_trending_topics(save_to_file=True)
                if self.summarizer:
                    summaries = self.summarize_topics(topics)
                    self.generate_report(summaries)
            
            # Schedule the job
            schedule.every(interval_minutes).minutes.do(monitoring_job)
            
            # Run initial job
            monitoring_job()
            
            # Keep running
            while True:
                schedule.run_pending()
                time.sleep(1)
                
        except KeyboardInterrupt:
            console.print("\n[yellow]Monitoring stopped by user.[/yellow]")
        except Exception as e:
            console.print(f"[red]Error in continuous monitoring: {str(e)}[/red]")
    
    def _display_trending_topics(self, topics: list, analysis: dict):
        """Display trending topics in a rich table."""
        console.print("\n[bold]📈 Trending Topics[/bold]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Rank", style="dim", width=6)
        table.add_column("Topic", style="bold", width=50)
        table.add_column("Score", justify="right", width=8)
        table.add_column("Articles", justify="right", width=8)
        table.add_column("Sources", width=15)
        table.add_column("Categories", width=15)
        
        for i, topic in enumerate(topics[:10], 1):
            table.add_row(
                str(i),
                topic['topic'][:47] + "..." if len(topic['topic']) > 50 else topic['topic'],
                f"{topic['trending_score']:.1f}",
                str(topic['article_count']),
                ", ".join(topic['sources'][:3]),
                ", ".join(topic['categories'][:2])
            )
        
        console.print(table)
        
        # Display analysis insights
        insights = self.analyzer.generate_topic_insights(topics)
        if insights:
            console.print("\n[bold]💡 Key Insights[/bold]")
            for insight in insights:
                console.print(f"• {insight}")
    
    def _display_summaries(self, summaries: list):
        """Display AI-generated summaries."""
        console.print("\n[bold]🤖 AI-Generated Summaries[/bold]")
        
        for i, summary in enumerate(summaries[:5], 1):
            panel = Panel(
                f"[bold]{summary['summary']}[/bold]\n\n"
                f"[dim]Sources: {', '.join(summary['sources'])}[/dim]\n"
                f"[dim]Categories: {', '.join(summary['categories'])}[/dim]",
                title=f"Topic {i}: {summary['topic'][:40]}...",
                border_style="blue"
            )
            console.print(panel)
            
            # Display insights
            if summary.get('insights'):
                console.print("[bold]Key Insights:[/bold]")
                for insight in summary['insights']:
                    console.print(f"• {insight}")
                console.print()
    
    def _display_report(self, report: str):
        """Display comprehensive report."""
        console.print("\n[bold]📊 Comprehensive Trending Topics Report[/bold]")
        
        panel = Panel(
            report,
            title="Global News Analysis Report",
            border_style="green",
            expand=True
        )
        console.print(panel)
    
    def _save_results(self, data: list, analysis: dict = None, filename_prefix: str = "results"):
        """Save results to JSON file."""
        os.makedirs(config.OUTPUT_DIR, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{config.OUTPUT_DIR}/{filename_prefix}_{timestamp}.json"
        
        output_data = {
            'timestamp': datetime.now().isoformat(),
            'data': data,
            'analysis': analysis
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        console.print(f"[green]Results saved to: {filename}[/green]")
    
    def _save_report(self, report: str):
        """Save report to text file."""
        os.makedirs(config.OUTPUT_DIR, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{config.OUTPUT_DIR}/trending_report_{timestamp}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"Global News Trending Topics Report\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 50 + "\n\n")
            f.write(report)
        
        console.print(f"[green]Report saved to: {filename}[/green]")

@click.group()
@click.version_option(version="1.0.0")
def cli():
    """Global News Topic Tracker - Scrape Google News and summarize trending topics using LLMs."""
    pass

@cli.command()
@click.option('--save/--no-save', default=True, help='Save results to file')
def track(save):
    """Track trending topics from Google News."""
    tracker = NewsTracker()
    tracker.track_trending_topics(save_to_file=save)

@cli.command()
@click.option('--save/--no-save', default=True, help='Save summaries to file')
def summarize(save):
    """Generate AI summaries for trending topics."""
    tracker = NewsTracker()
    topics = tracker.track_trending_topics(save_to_file=False)
    summaries = tracker.summarize_topics(topics)
    
    if save and config.SAVE_TO_FILE:
        tracker._save_results(summaries, None, 'topic_summaries')

@cli.command()
@click.option('--save/--no-save', default=True, help='Save report to file')
def report(save):
    """Generate comprehensive trending topics report."""
    tracker = NewsTracker()
    topics = tracker.track_trending_topics(save_to_file=False)
    summaries = tracker.summarize_topics(topics)
    report = tracker.generate_report(summaries)
    
    if save and config.SAVE_TO_FILE:
        tracker._save_report(report)

@cli.command()
@click.option('--interval', default=5, help='Monitoring interval in minutes')
def monitor(interval):
    """Monitor trending topics continuously."""
    tracker = NewsTracker()
    tracker.monitor_continuously(interval)

@cli.command()
def setup():
    """Set up the application and check configuration."""
    console.print("[bold blue]🔧 Setting up Global News Topic Tracker[/bold blue]")
    
    # Check Groq API key
    if config.GROQ_API_KEY and config.GROQ_API_KEY != 'your_groq_api_key_here':
        console.print("[green]✅ Groq API key configured[/green]")
    else:
        console.print("[red]❌ Groq API key not configured[/red]")
        console.print("[yellow]Please create a .env file with your Groq API key:[/yellow]")
        console.print("[dim]GROQ_API_KEY=your_actual_api_key_here[/dim]")
    
    # Create output directory
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    console.print(f"[green]✅ Output directory created: {config.OUTPUT_DIR}[/green]")
    
    # Test news sources
    console.print("[blue]Testing news sources...[/blue]")
    scraper = GoogleNewsScraper(1)  # Test with 1 article
    test_articles = scraper.fetch_rss_feed(config.NEWS_SOURCES[0])
    
    if test_articles:
        console.print(f"[green]✅ Successfully fetched {len(test_articles)} test articles[/green]")
    else:
        console.print("[red]❌ Failed to fetch test articles[/red]")
    
    console.print("\n[bold green]Setup complete![/bold green]")
    console.print("\nAvailable commands:")
    console.print("• [cyan]python main.py track[/cyan] - Track trending topics")
    console.print("• [cyan]python main.py summarize[/cyan] - Generate AI summaries")
    console.print("• [cyan]python main.py report[/cyan] - Generate comprehensive report")
    console.print("• [cyan]python main.py monitor[/cyan] - Continuous monitoring")

if __name__ == '__main__':
    cli()





