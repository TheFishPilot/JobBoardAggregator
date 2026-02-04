import scrapy
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings
import logging
import time
import os


class JobAggregator:
    """Main orchestrator for job board aggregation"""
    
    def __init__(self):
        self.settings = get_project_settings()
        self.logger = logging.getLogger(__name__)
    
    def run_spiders(self, spider_names=None):
        """Run specified spiders or all spiders"""
        if spider_names:
            spiders = spider_names
        else:
            spiders = ['indeed', 'remoteok']  # Skip linkedin by default due to anti-scraping
        
        self.logger.info(f"Starting job aggregation with spiders: {spiders}")
        
        process = CrawlerProcess(self.settings)
        
        for spider_name in spiders:
            try:
                process.crawl(spider_name)
                self.logger.info(f"Started spider: {spider_name}")
            except Exception as e:
                self.logger.error(f"Failed to start spider {spider_name}: {e}")
        
        # Start the crawling process
        process.start()
        
        self.logger.info("Job aggregation completed")


class JobAggregatorCLI:
    """Command-line interface for job aggregation"""
    
    def __init__(self):
        self.aggregator = JobAggregator()
    
    def run_all_spiders(self):
        """Run all configured spiders"""
        self.aggregator.run_spiders()
    
    def run_specific_spider(self, spider_name):
        """Run a specific spider"""
        self.aggregator.run_spiders([spider_name])
    
    def run_spiders_with_arguments(self, **kwargs):
        """Run spiders with custom arguments"""
        # Update settings with custom arguments
        for key, value in kwargs.items():
            if hasattr(self.aggregator.settings, key):
                setattr(self.aggregator.settings, key, value)
        
        self.aggregator.run_spiders()


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Job Board Aggregator CLI')
    parser.add_argument('--spiders', nargs='+', 
                       help='List of spiders to run (indeed, remoteok, linkedin_jobs)')
    parser.add_argument('--output-dir', default='output',
                       help='Output directory for exported files')
    parser.add_argument('--similarity-threshold', type=int, default=85,
                       help='Fuzzy matching similarity threshold (0-100)')
    parser.add_argument('--concurrent-requests', type=int, default=16,
                       help='Number of concurrent requests')
    parser.add_argument('--delay', type=float, default=2.0,
                       help='Download delay between requests')
    parser.add_argument('--log-level', default='INFO',
                       choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       help='Logging level')
    parser.add_argument('--database-url',
                       help='Database connection URL')
    parser.add_argument('--export-format', default='csv',
                       choices=['csv', 'json', 'both'],
                       help='Export format')
    
    args = parser.parse_args()
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, args.log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Set environment variables for scrapy
    os.environ['OUTPUT_DIR'] = args.output_dir
    os.environ['FUZZY_MATCH_THRESHOLD'] = str(args.similarity_threshold)
    os.environ['CONCURRENT_REQUESTS'] = str(args.concurrent_requests)
    os.environ['DOWNLOAD_DELAY'] = str(args.delay)
    os.environ['EXPORT_FORMAT'] = args.export_format
    
    if args.database_url:
        os.environ['DATABASE_URL'] = args.database_url
    
    # Run aggregator
    cli = JobAggregatorCLI()
    
    if args.spiders:
        for spider in args.spiders:
            print(f"Running spider: {spider}")
            cli.run_specific_spider(spider)
    else:
        print("Running all spiders...")
        cli.run_all_spiders()


if __name__ == '__main__':
    main()