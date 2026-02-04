import scrapy
from job_aggregator.items import JobItem
import time
import re


class LinkedInJobsSpider(scrapy.Spider):
    name = 'linkedin_jobs'
    allowed_domains = ['linkedin.com', 'jobs.lever.co', 'greenhouse.io']  # Alternative job boards
    start_urls = [
        'https://www.linkedin.com/jobs/search?keywords=software+engineer&location=United+States&f_E=2',  # Full-time
        'https://www.linkedin.com/jobs/search?keywords=data+scientist&location=United+States&f_E=2',
        'https://www.linkedin.com/jobs/search?keywords=web+developer&location=United+States&f_E=2',
    ]
    
    custom_settings = {
        'DOWNLOAD_DELAY': 3,
        'RANDOMIZE_DOWNLOAD_DELAY': True,
        'CONCURRENT_REQUESTS_PER_DOMAIN': 4,
    }
    
    def parse(self, response):
        """Parse job listings from LinkedIn Jobs search"""
        # Note: LinkedIn has strong anti-scraping measures
        # This spider serves as a template and may require proxy rotation
        
        job_cards = response.css('div.job-search-card')
        
        for job_card in job_cards:
            job_item = JobItem()
            job_item['source'] = 'LinkedIn'
            job_item['source_url'] = response.url
            
            # Extract title
            title = job_card.css('h3.job-search-card__title::text').get()
            if title:
                job_item['title'] = title.strip()
            
            # Extract company
            company = job_card_css('span.job-search-card__subtitle::text').get()
            if company:
                job_item['company'] = company.strip()
            
            # Extract location
            location = job_card.css('span.job-search-card__location::text').get()
            if location:
                job_item['location'] = location.strip()
            
            # Extract job link
            job_link = job_card.css('a.job-search-card__link-wrapper::attr(href)').get()
            if job_link:
                job_item['url'] = response.urljoin(job_link)
                
                # Since LinkedIn requires authentication, we'll extract what we can from the card
                job_item['scraped_at'] = time.time()
                yield job_item
        
        # Follow pagination (if available)
        next_page = response.css('button[aria-label="Next"]::attr(href)').get()
        if next_page:
            yield response.follow(next_page, self.parse)
    
    def parse_fallback(self, response):
        """Fallback parser for alternative job boards"""
        """Parse a generic job board as fallback"""
        job_item = JobItem()
        job_item['source'] = self.name
        job_item['source_url'] = response.url
        job_item['scraped_at'] = time.time()
        
        # Generic selectors that work on many job boards
        # Try multiple possible selectors for title
        title_selectors = [
            'h1::text',
            'h2::text',
            '.job-title::text',
            '.jobtitle::text',
            '[class*="title"]::text'
        ]
        
        for selector in title_selectors:
            title = response.css(selector).get()
            if title and title.strip():
                job_item['title'] = title.strip()
                break
        
        # Try multiple selectors for company
        company_selectors = [
            '.company-name::text',
            '.company::text',
            '[class*="company"]::text',
            'meta[name="twitter:app:name:iphone"]::attr(content)',
        ]
        
        for selector in company_selectors:
            company = response.css(selector).get()
            if company and company.strip():
                job_item['company'] = company.strip()
                break
        
        # Try multiple selectors for location
        location_selectors = [
            '.location::text',
            '.job-location::text',
            '[class*="location"]::text',
            'meta[name="description"]::attr(content)'
        ]
        
        for selector in location_selectors:
            location = response.css(selector).get()
            if location and location.strip():
                job_item['location'] = location.strip()
                break
        
        # Extract description
        description_selectors = [
            '.job-description *::text',
            '.description *::text',
            '[class*="description"] *::text',
            'main *::text'
        ]
        
        for selector in description_selectors:
            description = response.css(selector).getall()
            if description:
                job_item['description'] = ' '.join(description).strip()
                break
        
        # Check for remote indicator
        page_text = ' '.join(response.css('*::text').getall()).lower()
        if any(keyword in page_text for keyword in ['remote', 'work from home', 'wfh', 'telecommute']):
            job_item['is_remote'] = True
        else:
            job_item['is_remote'] = False
        
        yield job_item