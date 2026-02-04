#!/usr/bin/env python3
"""
Quick analysis and statistics script for scraped job data
"""

import pandas as pd
import json
import os
from collections import Counter
import glob
import argparse


class JobDataAnalyzer:
    """Analyze scraped job data and generate reports"""
    
    def __init__(self, output_dir='output'):
        self.output_dir = output_dir
        self.jobs_df = None
    
    def load_data(self):
        """Load data from CSV and JSON files"""
        all_jobs = []
        
        # Load CSV files
        csv_files = glob.glob(os.path.join(self.output_dir, '*.csv'))
        for csv_file in csv_files:
            try:
                df = pd.read_csv(csv_file)
                all_jobs.append(df)
                print(f"Loaded {len(df)} jobs from {os.path.basename(csv_file)}")
            except Exception as e:
                print(f"Error loading {csv_file}: {e}")
        
        # Load JSON files
        json_files = glob.glob(os.path.join(self.output_dir, '*.json'))
        for json_file in json_files:
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        df = pd.DataFrame(data)
                        all_jobs.append(df)
                        print(f"Loaded {len(df)} jobs from {os.path.basename(json_file)}")
            except Exception as e:
                print(f"Error loading {json_file}: {e}")
        
        if all_jobs:
            self.jobs_df = pd.concat(all_jobs, ignore_index=True)
            print(f"\nTotal jobs loaded: {len(self.jobs_df)}")
        else:
            print("No job data found in output directory")
    
    def analyze_sources(self):
        """Analyze job distribution by source"""
        if self.jobs_df is None:
            return
        
        print("\n" + "="*50)
        print("📊 JOB DISTRIBUTION BY SOURCE")
        print("="*50)
        
        source_counts = self.jobs_df['source'].value_counts()
        for source, count in source_counts.items():
            percentage = (count / len(self.jobs_df)) * 100
            print(f"{source:<15}: {count:>6} jobs ({percentage:>5.1f}%)")
    
    def analyze_categories(self):
        """Analyze job categories"""
        if self.jobs_df is None:
            return
        
        print("\n" + "="*50)
        print("📋 JOB CATEGORIES")
        print("="*50)
        
        if 'category' in self.jobs_df.columns:
            category_counts = self.jobs_df['category'].value_counts()
            for category, count in category_counts.head(10).items():
                percentage = (count / len(self.jobs_df)) * 100
                print(f"{category:<20}: {count:>6} jobs ({percentage:>5.1f}%)")
        else:
            print("Category data not available")
    
    def analyze_locations(self):
        """Analyze job locations"""
        if self.jobs_df is None:
            return
        
        print("\n" + "="*50)
        print("🌍 TOP LOCATIONS")
        print("="*50)
        
        if 'location' in self.jobs_df.columns:
            location_counts = self.jobs_df['location'].value_counts()
            for location, count in location_counts.head(15).items():
                percentage = (count / len(self.jobs_df)) * 100
                print(f"{location:<25}: {count:>6} jobs ({percentage:>5.1f}%)")
        else:
            print("Location data not available")
    
    def analyze_companies(self):
        """Analyze top hiring companies"""
        if self.jobs_df is None:
            return
        
        print("\n" + "="*50)
        print("🏢 TOP HIRING COMPANIES")
        print("="*50)
        
        if 'company' in self.jobs_df.columns:
            company_counts = self.jobs_df['company'].value_counts()
            for company, count in company_counts.head(15).items():
                percentage = (count / len(self.jobs_df)) * 100
                print(f"{company:<30}: {count:>6} jobs ({percentage:>5.1f}%)")
        else:
            print("Company data not available")
    
    def analyze_salary_data(self):
        """Analyze salary information"""
        if self.jobs_df is None:
            return
        
        print("\n" + "="*50)
        print("💰 SALARY ANALYSIS")
        print("="*50)
        
        if 'salary_min' in self.jobs_df.columns:
            # Filter out jobs without salary data
            salary_df = self.jobs_df[self.jobs_df['salary_min'].notna()]
            
            if len(salary_df) > 0:
                print(f"Jobs with salary data: {len(salary_df)} ({len(salary_df)/len(self.jobs_df)*100:.1f}%)")
                
                # Salary statistics
                print(f"\nMinimum Salary: ${salary_df['salary_min'].min():,.0f}")
                print(f"Maximum Salary: ${salary_df['salary_max'].max():,.0f}")
                print(f"Average Salary: ${salary_df['salary_min'].mean():,.0f}")
                print(f"Median Salary: ${salary_df['salary_min'].median():,.0f}")
                
                # Salary by job type
                if 'job_type' in salary_df.columns:
                    print("\nSalary by Job Type:")
                    salary_by_type = salary_df.groupby('job_type')['salary_min'].agg(['mean', 'count'])
                    for job_type, stats in salary_by_type.iterrows():
                        if job_type and not pd.isna(job_type):
                            print(f"  {job_type:<20}: ${stats['mean']:,.0f} avg ({stats['count']} jobs)")
            else:
                print("No salary data available")
        else:
            print("Salary data not available")
    
    def analyze_remote_jobs(self):
        """Analyze remote job statistics"""
        if self.jobs_df is None:
            return
        
        print("\n" + "="*50)
        print("🏠 REMOTE JOBS ANALYSIS")
        print("="*50)
        
        if 'is_remote' in self.jobs_df.columns:
            remote_count = self.jobs_df['is_remote'].sum()
            total_count = len(self.jobs_df)
            remote_percentage = (remote_count / total_count) * 100
            
            print(f"Remote Jobs: {remote_count} ({remote_percentage:.1f}%)")
            print(f"On-site Jobs: {total_count - remote_count} ({100-remote_percentage:.1f}%)")
            
            # Remote jobs by category
            remote_jobs = self.jobs_df[self.jobs_df['is_remote'] == True]
            if 'category' in remote_jobs.columns:
                print("\nRemote Jobs by Category:")
                remote_by_category = remote_jobs['category'].value_counts()
                for category, count in remote_by_category.head(10).items():
                    print(f"  {category:<20}: {count:>6} jobs")
        else:
            print("Remote job data not available")
    
    def analyze_skills(self):
        """Analyze most demanded skills"""
        if self.jobs_df is None:
            return
        
        print("\n" + "="*50)
        print("🛠️  MOST DEMANDED SKILLS")
        print("="*50)
        
        if 'skills' in self.jobs_df.columns:
            # Parse skills from string/list format
            all_skills = []
            for skills in self.jobs_df['skills'].dropna():
                if isinstance(skills, str):
                    # Try to parse as list-like string
                    skills_list = [skill.strip() for skill in skills.split(',') if skill.strip()]
                    all_skills.extend(skills_list)
                elif isinstance(skills, list):
                    all_skills.extend(skills)
            
            if all_skills:
                skill_counts = Counter(all_skills)
                for skill, count in skill_counts.most_common(20):
                    percentage = (count / len(self.jobs_df)) * 100
                    print(f"{skill:<25}: {count:>4} times ({percentage:>4.1f}%)")
            else:
                print("Skills data not available")
        else:
            print("Skills data not available")
    
    def generate_summary_report(self, output_file='job_summary.txt'):
        """Generate a text summary report"""
        if self.jobs_df is None:
            return
        
        report = []
        report.append("JOB BOARD AGGREGATOR SUMMARY REPORT")
        report.append("=" * 50)
        report.append(f"Total Jobs Analyzed: {len(self.jobs_df)}")
        report.append(f"Analysis Date: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # Sources
        report.append("SOURCES:")
        if 'source' in self.jobs_df.columns:
            for source, count in self.jobs_df['source'].value_counts().items():
                report.append(f"  {source}: {count} jobs")
        report.append("")
        
        # Categories
        if 'category' in self.jobs_df.columns:
            report.append("CATEGORIES:")
            for category, count in self.jobs_df['category'].value_counts().items():
                report.append(f"  {category}: {count} jobs")
        report.append("")
        
        # Locations
        if 'location' in self.jobs_df.columns:
            report.append("TOP LOCATIONS:")
            for location, count in self.jobs_df['location'].value_counts().head(10).items():
                report.append(f"  {location}: {count} jobs")
        report.append("")
        
        # Salary summary
        if 'salary_min' in self.jobs_df.columns:
            salary_df = self.jobs_df[self.jobs_df['salary_min'].notna()]
            if len(salary_df) > 0:
                report.append("SALARY SUMMARY:")
                report.append(f"  Average Salary: ${salary_df['salary_min'].mean():,.0f}")
                report.append(f"  Median Salary: ${salary_df['salary_min'].median():,.0f}")
                report.append(f"  Range: ${salary_df['salary_min'].min():,.0f} - ${salary_df['salary_max'].max():,.0f}")
                report.append("")
        
        report_text = '\n'.join(report)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(report_text)
        
        print(f"\n📄 Summary report saved to: {output_file}")
    
    def run_full_analysis(self):
        """Run complete analysis"""
        print("🔍 Starting Job Data Analysis...")
        print("=" * 50)
        
        self.load_data()
        
        if self.jobs_df is not None:
            self.analyze_sources()
            self.analyze_categories()
            self.analyze_locations()
            self.analyze_companies()
            self.analyze_salary_data()
            self.analyze_remote_jobs()
            self.analyze_skills()
            
            print("\n" + "=" * 50)
            print("📊 GENERATING SUMMARY REPORT")
            print("=" * 50)
            self.generate_summary_report()
            
            print("\n✅ Analysis completed!")
        else:
            print("❌ No data to analyze")


def main():
    parser = argparse.ArgumentParser(description='Analyze scraped job data')
    parser.add_argument('--output-dir', default='output', help='Output directory containing job data')
    parser.add_argument('--summary-only', action='store_true', help='Only generate summary report')
    
    args = parser.parse_args()
    
    analyzer = JobDataAnalyzer(args.output_dir)
    
    if args.summary_only:
        analyzer.load_data()
        analyzer.generate_summary_report()
    else:
        analyzer.run_full_analysis()


if __name__ == '__main__':
    main()