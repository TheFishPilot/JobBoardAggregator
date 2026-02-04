import scrapy


class JobItem(scrapy.Item):
    # Core job information
    title = scrapy.Field()
    company = scrapy.Field()
    location = scrapy.Field()
    description = scrapy.Field()
    url = scrapy.Field()
    
    # Job metadata
    job_type = scrapy.Field()  # Full-time, part-time, contract, etc.
    salary = scrapy.Field()
    requirements = scrapy.Field()
    
    # Source information
    source = scrapy.Field()  # Name of the job board
    source_url = scrapy.Field()  # URL of the search results page
    
    # Temporal information
    posted_date = scrapy.Field()  # When the job was posted
    scraped_at = scrapy.Field()  # When we scraped it
    
    # Job attributes
    is_remote = scrapy.Field()
    
    # Additional metadata
    tags = scrapy.Field()  # Skill tags, categories, etc.
    apply_url = scrapy.Field()  # Application URL if different from job URL