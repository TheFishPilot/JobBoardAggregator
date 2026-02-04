import scrapy
from job_aggregator.items import JobItem
import time


class IndeedSpider(scrapy.Spider):
    name = 'indeed'
    allowed_domains = ['indeed.com']
    start_urls = [
        'https://www.indeed.com/jobs?q=software+engineer&l=United+States',
        'https://www.indeed.com/jobs?q=data+scientist&l=United+States',
        'https://www.indeed.com/jobsq=web+developer&l=United+States',
    ]
    
    def parse(self, response):
        # Parse job listings from search results page
        job_cards = response.css('div.job_seen_beacon')
        
        for job_card in job_cards:
            job_item = JobItem()
            job_item['source'] = 'Indeed'
            job_item['source_url'] = response.url
            
            # Extract basic info from search results
            title = job_card.css('h2.jobTitle::text').get()
            if title:
                job_item['title'] = title.strip()
            
            company = job_card.css('span.companyName::text').get()
            if company:
                job_item['company'] = company.strip()
            
            location = job_card.css('div.companyLocation::text').get()
            if location:
                job_item['location'] = location.strip()
            
            salary = job_card.css('div.salary-snippet-container::text').get()
            if salary:
                job_item['salary'] = salary.strip()
            
            # Extract job link
            job_link = job_card.css('a.jcs-JobTitle::attr(href)').get()
            if job_link:
                job_item['url'] = response.urljoin(job_link)
                yield response.follow(job_link, self.parse_job_details, meta={'item': job_item})
        
        # Follow pagination
        next_page = response.css('a[aria-label="Next Page"]::attr(href)').get()
        if next_page:
            yield response.follow(next_page, self.parse)
    
    def parse_job_details(self, response):
        """Parse detailed job information from individual job page"""
        job_item = response.meta.get('item')
        
        # Extract job description
        description = response.css('div#jobDescriptionText *::text').getall()
        if description:
            job_item['description'] = ' '.join(description).strip()
        
        # Extract job type (full-time, part-time, etc.)
        job_type = response.css('div[data-testid="attribute_snippet_testid"]::text').getall()
        if job_type:
            job_item['job_type'] = ', '.join(job_type)
        
        # Extract remote information
        remote_text = ' '.join(response.css('div[data-testid="remoteWorkPolicy"] *::text').getall())
        if remote_text and 'remote' in remote_text.lower():
            job_item['is_remote'] = True
        else:
            job_item['is_remote'] = False
        
        # Extract posted date
        posted_date = response.css('span[data-testid="myJobsStateDate"]::text').get()
        if posted_date:
            job_item['posted_date'] = self._parse_date(posted_date)
        
        # Extract additional details
        requirements = response.css('div#qualificationsSection *::text').getall()
        if requirements:
            job_item['requirements'] = ' '.join(requirements).strip()
        
        job_item['scraped_at'] = time.time()
        
        yield job_item
    
    def _parse_date(self, date_str):
        """Parse relative dates like 'Posted 3 days ago'"""
        if not date_str:
            return None
        
        date_str = date_str.lower().strip()
        
        if 'today' in date_str or 'just posted' in date_str:
            return time.strftime('%Y-%m-%d')
        elif 'day' in date_str:
            days = int(date_str.split()[1]) if date_str.split()[1].isdigit() else 1
            return time.strftime('%Y-%m-%d', time.gmtime(time.time() - days * 86400))
        elif 'hour' in date_str:
            return time.strftime('%Y-%m-%d')
        else:
            return time.strftime('%Y-%m-%d')