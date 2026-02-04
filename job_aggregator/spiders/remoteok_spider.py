import scrapy
from job_aggregator.items import JobItem
import time
import json


class RemoteOKSpider(scrapy.Spider):
    name = 'remoteok'
    allowed_domains = ['remoteok.com']
    start_urls = ['https://remoteok.io/remote-dev-jobs']
    
    def parse(self, response):
        """Parse job listings from RemoteOK"""
        jobs = response.css('tr.job')
        
        for job in jobs:
            job_item = JobItem()
            job_item['source'] = 'RemoteOK'
            job_item['source_url'] = response.url
            job_item['is_remote'] = True  # All jobs on RemoteOK are remote
            
            # Extract job title and URL
            title_element = job.css('td.title a.cell')
            if title_element:
                job_item['title'] = title_element.css('::text').get('').strip()
                job_url = title_element.css('::attr(href)').get()
                if job_url:
                    job_item['url'] = response.urljoin(job_url)
            
            # Extract company
            company = job.css('td.company span[itemprop="name"]::text').get()
            if company:
                job_item['company'] = company.strip()
            
            # Extract location (usually remote/global)
            location = job.css('td.location::text').get()
            if location:
                job_item['location'] = location.strip()
            else:
                job_item['location'] = 'Remote'
            
            # Extract tags/job type
            tags = job.css('td.tags a::text').getall()
            if tags:
                job_item['job_type'] = ', '.join([tag.strip() for tag in tags if tag.strip()])
            
            # Extract salary if available
            salary = job.css('td.salary::text').get()
            if salary:
                job_item['salary'] = salary.strip()
            
            # Extract description
            description = job.css('td.description::text').get()
            if description:
                job_item['description'] = description.strip()
            
            # Extract posted date
            time_element = job.css('td.time time::attr(datetime)').get()
            if time_element:
                job_item['posted_date'] = time_element[:10]  # Extract YYYY-MM-DD
            
            job_item['scraped_at'] = time.time()
            
            # Follow job URL for more details
            if job_item.get('url'):
                yield response.follow(job_item['url'], self.parse_job_details, meta={'item': job_item})
    
    def parse_job_details(self, response):
        """Parse detailed job information from individual job page"""
        job_item = response.meta.get('item')
        
        # Get job description from script tag or content
        script_data = response.css('script[type="application/ld+json"]::text').get()
        if script_data:
            try:
                job_data = json.loads(script_data)
                if isinstance(job_data, list):
                    job_data = job_data[0]
                
                # Extract description from structured data
                description = job_data.get('description')
                if description and isinstance(description, str):
                    job_item['description'] = description
                elif description:
                    job_item['description'] = str(description)
            except json.JSONDecodeError:
                pass
        
        # Fallback: extract from description div
        if not job_item.get('description'):
            description = response.css('div.description *::text').getall()
            if description:
                job_item['description'] = ' '.join(description).strip()
        
        # Extract additional requirements
        requirements_section = response.css('div:contains("Requirements") + *::text').getall()
        if requirements_section:
            job_item['requirements'] = ' '.join(requirements_section).strip()
        
        # Extract company details
        company_details = response.css('div.company h3::text, div.company p::text').getall()
        if company_details:
            company_info = ' '.join([detail.strip() for detail in company_details if detail.strip()])
            if company_info and not job_item.get('company'):
                job_item['company'] = company_info
        
        yield job_item