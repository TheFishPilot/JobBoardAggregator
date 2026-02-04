import os
import json
import csv
import sqlite3
from sqlalchemy import create_engine, Column, Integer, String, Text, Float, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
import logging

Base = declarative_base()


class JobModel(Base):
    """SQLAlchemy model for job storage"""
    __tablename__ = 'jobs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(500), nullable=False)
    company = Column(String(200), nullable=False)
    location = Column(String(200), nullable=False)
    description = Column(Text)
    url = Column(String(1000), unique=True)
    job_type = Column(String(100))
    salary_original = Column(String(200))
    salary_min = Column(Integer)
    salary_max = Column(Integer)
    salary_period = Column(String(20))
    requirements = Column(Text)
    source = Column(String(50), nullable=False)
    source_url = Column(String(1000))
    posted_date = Column(String(20))
    scraped_at = Column(DateTime, default=datetime.utcnow)
    is_remote = Column(Boolean, default=False)
    category = Column(String(100))
    skills = Column(Text)  # Store as JSON string
    apply_url = Column(String(1000))


class DatabasePipeline:
    """Pipeline for storing jobs in database"""
    
    def __init__(self, database_url: str = None):
        self.database_url = database_url or os.getenv('DATABASE_URL', 'sqlite:///jobs.db')
        self.engine = create_engine(self.database_url)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
        self.logger = logging.getLogger(__name__)
        self.processed_count = 0
        self.duplicate_count = 0
    
    def open_spider(self, spider):
        """Initialize spider-specific data"""
        self.spider_name = spider.name
        self.processed_count = 0
        self.duplicate_count = 0
        self.logger.info(f"Opening {self.spider_name} database pipeline")
    
    def close_spider(self, spider):
        """Clean up and log statistics"""
        self.logger.info(
            f"Spider {self.spider_name} processed {self.processed_count} jobs "
            f"({self.duplicate_count} duplicates removed)"
        )
    
    def process_item(self, item, spider):
        """Process and store job item"""
        session = self.Session()
        
        try:
            # Check if job already exists by URL
            existing_job = session.query(JobModel).filter_by(url=item.get('url')).first()
            
            if existing_job:
                self.duplicate_count += 1
                self.logger.debug(f"Duplicate job found: {item.get('title')}")
                return None
            
            # Convert item to model
            job_model = JobModel()
            
            # Map item fields to model fields
            text_fields = ['title', 'company', 'location', 'description', 'job_type',
                         'salary_original', 'requirements', 'source', 'source_url',
                         'posted_date', 'category']
            
            for field in text_fields:
                if field in item:
                    setattr(job_model, field, item[field])
            
            # Numeric fields
            if 'salary_min' in item:
                job_model.salary_min = item['salary_min']
            if 'salary_max' in item:
                job_model.salary_max = item['salary_max']
            if 'salary_period' in item:
                job_model.salary_period = item['salary_period']
            
            # Boolean fields
            if 'is_remote' in item:
                job_model.is_remote = bool(item['is_remote'])
            
            # Timestamp
            if 'scraped_at' in item:
                job_model.scraped_at = datetime.fromtimestamp(item['scraped_at'])
            
            # Skills as JSON
            if 'skills' in item:
                job_model.skills = json.dumps(item['skills'])
            
            # URL fields
            if 'apply_url' in item:
                job_model.apply_url = item['apply_url']
            
            session.add(job_model)
            session.commit()
            
            self.processed_count += 1
            self.logger.debug(f"Stored job: {item.get('title', 'Unknown')}")
            
            return item
            
        except Exception as e:
            self.logger.error(f"Error storing job {item.get('title', 'Unknown')}: {e}")
            session.rollback()
            return item  # Return item to continue processing
        
        finally:
            session.close()


class CSVPipeline:
    """Pipeline for exporting jobs to CSV"""
    
    def __init__(self, output_dir: str = 'output'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.file = None
        self.writer = None
        self.processed_count = 0
    
    def open_spider(self, spider):
        """Initialize CSV file for spider"""
        filename = f"{spider.name}_jobs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = os.path.join(self.output_dir, filename)
        
        self.file = open(filepath, 'w', newline='', encoding='utf-8')
        
        # Define CSV columns
        fieldnames = [
            'title', 'company', 'location', 'description', 'url', 'job_type',
            'salary_original', 'salary_min', 'salary_max', 'salary_period',
            'requirements', 'source', 'source_url', 'posted_date', 'scraped_at',
            'is_remote', 'category', 'skills', 'apply_url'
        ]
        
        self.writer = csv.DictWriter(self.file, fieldnames=fieldnames)
        self.writer.writeheader()
        
        print(f"CSV file created: {filepath}")
    
    def close_spider(self, spider):
        """Close CSV file"""
        if self.file:
            self.file.close()
        print(f"CSV export complete. Processed {self.processed_count} items.")
    
    def process_item(self, item, spider):
        """Write item to CSV"""
        if self.writer:
            # Convert skills list to string
            if 'skills' in item and isinstance(item['skills'], list):
                item = item.copy()
                item['skills'] = ', '.join(item['skills'])
            
            self.writer.writerow(item)
            self.processed_count += 1
        
        return item


class JSONPipeline:
    """Pipeline for exporting jobs to JSON"""
    
    def __init__(self, output_dir: str = 'output'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.items = []
    
    def open_spider(self, spider):
        """Initialize JSON export for spider"""
        print(f"JSON export initialized for {spider.name}")
    
    def close_spider(self, spider):
        """Save items to JSON file"""
        filename = f"{spider.name}_jobs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.items, f, indent=2, default=str, ensure_ascii=False)
        
        print(f"JSON file created: {filepath}")
        print(f"JSON export complete. Processed {len(self.items)} items.")
    
    def process_item(self, item, spider):
        """Add item to JSON export"""
        self.items.append(dict(item))
        return item