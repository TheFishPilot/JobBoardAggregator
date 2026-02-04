from itemadapter import ItemAdapter
from job_aggregator.utils.data_normalizer import DataNormalizer
from job_aggregator.utils.fuzzy_deduplicator import FuzzyDeduplicator
import logging


class DataCleaningPipeline:
    """Pipeline for cleaning and normalizing job data"""
    
    def __init__(self):
        self.normalizer = DataNormalizer()
        self.logger = logging.getLogger(__name__)
        self.processed_count = 0
        self.cleaned_count = 0
    
    def open_spider(self, spider):
        """Initialize pipeline"""
        self.processed_count = 0
        self.cleaned_count = 0
        self.logger.info(f"Data cleaning pipeline initialized for {spider.name}")
    
    def close_spider(self, spider):
        """Log cleaning statistics"""
        self.logger.info(
            f"Data cleaning complete for {spider.name}: "
            f"{self.processed_count} items processed, "
            f"{self.cleaned_count} items successfully cleaned"
        )
    
    def process_item(self, item, spider):
        """Clean and normalize job item"""
        adapter = ItemAdapter(item)
        self.processed_count += 1
        
        try:
            # Convert to dict for processing
            item_dict = dict(adapter)
            
            # Apply normalization
            cleaned_item = self.normalizer.normalize_item(item_dict)
            
            # Validate required fields
            if not self._validate_item(cleaned_item):
                self.logger.warning(f"Invalid item after cleaning: {cleaned_item.get('title', 'Unknown')}")
                return None
            
            self.cleaned_count += 1
            self.logger.debug(f"Cleaned item: {cleaned_item.get('title', 'Unknown')}")
            
            return cleaned_item
            
        except Exception as e:
            self.logger.error(f"Error cleaning item: {e}")
            return None
    
    def _validate_item(self, item) -> bool:
        """Validate that item has required fields"""
        required_fields = ['title', 'company', 'source']
        
        for field in required_fields:
            if not item.get(field) or not item[field].strip():
                return False
        
        # Additional validation
        if item.get('title') and len(item['title']) < 10:
            return False
        
        if item.get('company') and len(item['company']) < 2:
            return False
        
        return True


class FuzzyDeduplicationPipeline:
    """Pipeline for fuzzy matching and duplicate removal"""
    
    def __init__(self, similarity_threshold: int = 85):
        self.deduplicator = FuzzyDeduplicator(similarity_threshold)
        self.logger = logging.getLogger(__name__)
        self.processed_count = 0
        self.duplicate_count = 0
    
    def open_spider(self, spider):
        """Initialize deduplication"""
        self.processed_count = 0
        self.duplicate_count = 0
        self.logger.info(f"Deduplication pipeline initialized for {spider.name}")
    
    def close_spider(self, spider):
        """Log deduplication statistics"""
        stats = self.deduplicator.get_statistics()
        
        self.logger.info(
            f"Deduplication complete for {spider.name}: "
            f"{self.processed_count} items processed, "
            f"{self.duplicate_count} duplicates removed"
        )
        
        self.logger.info(f"Deduplication stats: {stats}")
    
    def process_item(self, item, spider):
        """Remove duplicates using fuzzy matching"""
        self.processed_count += 1
        
        try:
            is_duplicate, processed_item = self.deduplicator.process_item(item)
            
            if is_duplicate:
                self.duplicate_count += 1
                self.logger.debug(f"Duplicate removed: {item.get('title', 'Unknown')}")
                return None
            
            return processed_item
            
        except Exception as e:
            self.logger.error(f"Error in deduplication: {e}")
            return item


class ValidationPipeline:
    """Pipeline for final validation and filtering"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.processed_count = 0
        self.passed_count = 0
    
    def open_spider(self, spider):
        """Initialize validation"""
        self.processed_count = 0
        self.passed_count = 0
        self.logger.info(f"Validation pipeline initialized for {spider.name}")
    
    def close_spider(self, spider):
        """Log validation statistics"""
        self.logger.info(
            f"Validation complete for {spider.name}: "
            f"{self.processed_count} items processed, "
            f"{self.passed_count} items passed validation"
        )
    
    def process_item(self, item, spider):
        """Final validation and filtering"""
        self.processed_count += 1
        
        if self._validate_final_item(item):
            self.passed_count += 1
            return item
        else:
            self.logger.warning(f"Item failed final validation: {item.get('title', 'Unknown')}")
            return None
    
    def _validate_final_item(self, item) -> bool:
        """Final validation rules"""
        # Check for spam/low-quality content
        title = item.get('title', '').lower()
        description = item.get('description', '').lower()
        
        spam_keywords = ['click here', 'apply now', 'urgent', 'immediate hire', 'no experience']
        if any(keyword in title or keyword in description for keyword in spam_keywords):
            return False
        
        # Check for reasonable title length
        if len(title) < 15 or len(title) > 200:
            return False
        
        # Check for reasonable description
        if len(description) < 50 or len(description) > 10000:
            return False
        
        # Check for blocked companies or locations
        blocked_sources = ['scam company', 'fake company']
        company = item.get('company', '').lower()
        if any(blocked in company for blocked in blocked_sources):
            return False
        
        return True