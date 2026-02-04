import hashlib
from typing import List, Dict, Any, Tuple
from thefuzz import fuzz
import logging


class FuzzyDeduplicator:
    """Deduplicate job listings using fuzzy string matching"""
    
    def __init__(self, similarity_threshold: int = 85):
        self.similarity_threshold = similarity_threshold
        self.seen_jobs = {}
        self.logger = logging.getLogger(__name__)
    
    def _create_fingerprint(self, job: Dict[str, Any]) -> str:
        """Create a fingerprint for quick exact duplicate detection"""
        key_fields = ['title', 'company', 'location']
        fingerprint_data = []
        
        for field in key_fields:
            value = job.get(field, '').lower().strip()
            if value:
                fingerprint_data.append(value)
        
        fingerprint = '|'.join(fingerprint_data)
        return hashlib.md5(fingerprint.encode()).hexdigest()
    
    def _calculate_similarity(self, job1: Dict[str, Any], job2: Dict[str, Any]) -> float:
        """Calculate similarity between two jobs using multiple fields"""
        weights = {
            'title': 0.4,
            'company': 0.3,
            'location': 0.2,
            'description': 0.1
        }
        
        total_similarity = 0
        total_weight = 0
        
        for field, weight in weights.items():
            val1 = str(job1.get(field, '')).lower()
            val2 = str(job2.get(field, '')).lower()
            
            if val1 and val2:
                # Use different fuzzy matching methods for different fields
                if field == 'title':
                    similarity = fuzz.token_sort_ratio(val1, val2)
                elif field == 'company':
                    similarity = fuzz.partial_ratio(val1, val2)
                else:
                    similarity = fuzz.ratio(val1, val2)
                
                total_similarity += similarity * weight
                total_weight += weight
        
        return total_similarity / total_weight if total_weight > 0 else 0
    
    def _is_exact_duplicate(self, job: Dict[str, Any]) -> bool:
        """Check for exact duplicates using fingerprint"""
        fingerprint = self._create_fingerprint(job)
        
        if fingerprint in self.seen_jobs:
            self.logger.debug(f"Exact duplicate found: {job.get('title', 'Unknown')}")
            return True
        
        self.seen_jobs[fingerprint] = job
        return False
    
    def _find_similar_jobs(self, job: Dict[str, Any]) -> List[Tuple[Dict[str, Any], float]]:
        """Find similar jobs from previously seen jobs"""
        similar_jobs = []
        
        for fingerprint, seen_job in self.seen_jobs.items():
            similarity = self._calculate_similarity(job, seen_job)
            
            if similarity >= self.similarity_threshold:
                similar_jobs.append((seen_job, similarity))
        
        return similar_jobs
    
    def _select_best_job(self, new_job: Dict[str, Any], similar_jobs: List[Tuple[Dict[str, Any], float]]) -> Dict[str, Any]:
        """Select the best job among duplicates based on data quality"""
        candidates = [new_job] + [job for job, _ in similar_jobs]
        
        def score_job(job: Dict[str, Any]) -> int:
            score = 0
            
            # Prefer jobs with complete information
            if job.get('description') and len(job['description']) > 100:
                score += 2
            if job.get('salary_min'):
                score += 1
            if job.get('requirements'):
                score += 1
            if job.get('skills'):
                score += 1
            
            # Prefer jobs from more reliable sources (source preference)
            source_preference = {'LinkedIn': 3, 'Indeed': 2, 'RemoteOK': 1}
            score += source_preference.get(job.get('source', ''), 0)
            
            # Prefer more recent jobs
            if job.get('scraped_at'):
                score += int(job['scraped_at'])
            
            return score
        
        best_job = max(candidates, key=score_job)
        return best_job
    
    def process_job(self, job: Dict[str, Any]) -> Tuple[bool, Dict[str, Any]]:
        """
        Process a job and determine if it's a duplicate
        
        Returns:
            Tuple of (is_duplicate, processed_job)
        """
        # Check for exact duplicate first
        if self._is_exact_duplicate(job):
            return True, None
        
        # Find similar jobs
        similar_jobs = self._find_similar_jobs(job)
        
        if similar_jobs:
            # Select the best job among duplicates
            best_job = self._select_best_job(job, similar_jobs)
            
            # If the new job is the best, update the stored version
            fingerprint = self._create_fingerprint(best_job)
            self.seen_jobs[fingerprint] = best_job
            
            # Return whether the new job was kept
            if best_job is job:
                self.logger.info(f"Kept new job: {job.get('title', 'Unknown')} (replaced similar)")
                return False, job
            else:
                self.logger.info(f"Rejected duplicate: {job.get('title', 'Unknown')} (kept better version)")
                return True, None
        
        # No duplicates found
        fingerprint = self._create_fingerprint(job)
        self.seen_jobs[fingerprint] = job
        return False, job
    
    def get_statistics(self) -> Dict[str, int]:
        """Get deduplication statistics"""
        total_jobs = len(self.seen_jobs)
        
        # Count by source
        source_counts = {}
        for job in self.seen_jobs.values():
            source = job.get('source', 'Unknown')
            source_counts[source] = source_counts.get(source, 0) + 1
        
        return {
            'total_unique_jobs': total_jobs,
            'jobs_by_source': source_counts,
            'similarity_threshold': self.similarity_threshold
        }
    
    def clear(self):
        """Clear all seen jobs"""
        self.seen_jobs.clear()
        self.logger.info("Deduplicator cleared")