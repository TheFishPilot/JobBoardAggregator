import re
import unicodedata
from typing import Optional, Dict, Any


def clean_text(text: str) -> str:
    """Clean and normalize text data"""
    if not text:
        return ''
    
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    # Normalize unicode characters
    text = unicodedata.normalize('NFKD', text)
    
    # Remove control characters
    text = ''.join(char for char in text if unicodedata.category(char)[0] != 'C')
    
    # Remove HTML entities
    text = re.sub(r'&[a-zA-Z]+;', '', text)
    
    # Remove non-ascii characters for standardization
    text = text.encode('ascii', 'ignore').decode('ascii')
    
    return text.strip()


def normalize_job_type(job_type: str) -> str:
    """Normalize job type strings"""
    if not job_type:
        return ''
    
    job_type_lower = job_type.lower()
    
    # Standardize common job types
    type_mapping = {
        'full-time': 'Full-time',
        'full time': 'Full-time',
        'ft': 'Full-time',
        'part-time': 'Part-time',
        'part time': 'Part-time',
        'pt': 'Part-time',
        'contract': 'Contract',
        'temporary': 'Contract',
        'freelance': 'Contract',
        'intern': 'Internship',
        'internship': 'Internship',
        'remote': 'Remote',
        'work from home': 'Remote',
        'wfh': 'Remote',
    }
    
    for key, value in type_mapping.items():
        if key in job_type_lower:
            return value
    
    return job_type.title()


def normalize_location(location: str) -> str:
    """Normalize location strings"""
    if not location:
        return ''
    
    location = clean_text(location)
    
    # Remove common location suffixes
    suffixes_to_remove = [', united states', ', usa', ', us', ', remote']
    for suffix in suffixes_to_remove:
        if location.lower().endswith(suffix):
            location = location[:-len(suffix)].strip()
    
    # Standardize state abbreviations
    state_mapping = {
        'california': 'CA', 'new york': 'NY', 'texas': 'TX',
        'florida': 'FL', 'illinois': 'IL', 'pennsylvania': 'PA',
    }
    
    for state, abbreviation in state_mapping.items():
        if state.lower() in location.lower():
            location = location.lower().replace(state, abbreviation.upper())
    
    return location


def extract_salary_info(salary: str) -> Dict[str, Any]:
    """Extract structured salary information from salary string"""
    if not salary:
        return {}
    
    result = {'original': salary, 'min': None, 'max': None, 'period': None}
    
    # Remove currency symbols and clean
    salary = re.sub(r'[$,€,£]', '', salary)
    
    # Find salary range
    range_match = re.search(r'(\d+,?\d*)\s*[-–to]\s*(\d+,?\d*)', salary)
    if range_match:
        result['min'] = int(range_match.group(1).replace(',', ''))
        result['max'] = int(range_match.group(2).replace(',', ''))
    else:
        # Find single salary value
        single_match = re.search(r'(\d+,?\d*)', salary)
        if single_match:
            result['min'] = int(single_match.group(1).replace(',', ''))
            result['max'] = result['min']
    
    # Determine salary period
    if any(word in salary.lower() for word in ['hour', 'hr', '/hr']):
        result['period'] = 'hourly'
    elif any(word in salary.lower() for word in ['year', 'yr', '/yr', 'annually']):
        result['period'] = 'yearly'
    elif any(word in salary.lower() for word in ['month', 'mo', '/mo']):
        result['period'] = 'monthly'
    
    return result


def detect_job_category(title: str, description: str) -> str:
    """Detect job category based on title and description"""
    title_lower = title.lower() if title else ''
    desc_lower = description.lower() if description else ''
    text = f"{title_lower} {desc_lower}"
    
    categories = {
        'Software Engineering': [
            'software engineer', 'developer', 'programmer', 'full stack', 'backend',
            'frontend', 'devops', 'software development', 'web developer'
        ],
        'Data Science': [
            'data scientist', 'data analyst', 'machine learning', 'ai', 'artificial intelligence',
            'data engineer', 'analytics', 'big data', 'data mining'
        ],
        'DevOps': [
            'devops', 'site reliability', 'sre', 'infrastructure', 'cloud',
            'aws', 'azure', 'gcp', 'kubernetes', 'docker'
        ],
        'Product Management': [
            'product manager', 'product owner', 'program manager', 'project manager'
        ],
        'UI/UX Design': [
            'ux designer', 'ui designer', 'product designer', 'user experience',
            'user interface', 'designer'
        ],
        'Marketing': [
            'marketing', 'digital marketing', 'growth', 'seo', 'content marketing',
            'social media', 'brand'
        ]
    }
    
    # Score categories based on keyword matches
    category_scores = {}
    for category, keywords in categories.items():
        score = sum(1 for keyword in keywords if keyword in text)
        if score > 0:
            category_scores[category] = score
    
    if category_scores:
        return max(category_scores, key=category_scores.get)
    
    return 'General'


def extract_skills(description: str) -> list:
    """Extract technical skills from job description"""
    if not description:
        return []
    
    desc_lower = description.lower()
    
    # Common technical skills
    skills = {
        'Programming Languages': [
            'python', 'javascript', 'java', 'c++', 'c#', 'ruby', 'go', 'rust',
            'typescript', 'php', 'swift', 'kotlin', 'scala', 'perl', 'r'
        ],
        'Web Technologies': [
            'react', 'angular', 'vue', 'node.js', 'django', 'flask',
            'express', 'spring', 'laravel', 'rails', 'next.js', 'nuxt'
        ],
        'Databases': [
            'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch',
            'oracle', 'microsoft sql server', 'nosql', 'graphql'
        ],
        'Cloud & DevOps': [
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins',
            'terraform', 'ansible', 'ci/cd', 'gitlab', 'github actions'
        ],
        'Data Science & ML': [
            'machine learning', 'deep learning', 'tensorflow', 'pytorch',
            'pandas', 'numpy', 'scikit-learn', 'jupyter', 'tableau'
        ]
    }
    
    extracted_skills = []
    for category, skill_list in skills.items():
        for skill in skill_list:
            if skill in desc_lower:
                extracted_skills.append(skill)
    
    return list(set(extracted_skills))  # Remove duplicates


class DataNormalizer:
    """Main class for normalizing job data"""
    
    def normalize_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize a job item"""
        normalized = item.copy()
        
        # Clean all text fields
        text_fields = ['title', 'company', 'location', 'description', 'job_type', 'requirements']
        for field in text_fields:
            if field in normalized and normalized[field]:
                normalized[field] = clean_text(normalized[field])
        
        # Normalize specific fields
        if 'job_type' in normalized:
            normalized['job_type'] = normalize_job_type(normalized['job_type'])
        
        if 'location' in normalized:
            normalized['location'] = normalize_location(normalized['location'])
        
        # Extract salary information
        if 'salary' in normalized:
            salary_info = extract_salary_info(normalized['salary'])
            normalized.update({
                'salary_original': normalized['salary'],
                'salary_min': salary_info.get('min'),
                'salary_max': salary_info.get('max'),
                'salary_period': salary_info.get('period')
            })
        
        # Detect job category
        if 'title' in normalized or 'description' in normalized:
            normalized['category'] = detect_job_category(
                normalized.get('title', ''),
                normalized.get('description', '')
            )
        
        # Extract skills
        if 'description' in normalized:
            normalized['skills'] = extract_skills(normalized['description'])
        
        return normalized