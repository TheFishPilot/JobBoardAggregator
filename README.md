# JobBoardAggregator: Intelligent Career Scouter
**A multi-source job aggregator that cleans, categorizes, and analyzes career opportunities.**

## Project Philosophy
**JobBoardAggregator** is built to cut through the noise of modern job hunting. It autonomously crawls multiple platforms, normalizes varying data formats, and applies keyword-based analysis to find the best-fit roles. This project showcases proficiency in **web crawling (Scrapy)**, **data normalization**, and **automation scripts**.

## Key Features
- **Distributed Scraping**: Built on the Scrapy framework for high-efficiency concurrent requests.
- **Data Deduplication**: Intelligent hashing to ensure unique listings across multiple job boards.
- **Skill Extraction**: Automatically tags jobs based on required tech stacks detected in descriptions.
- **Health Check monitoring**: Integrated scripts to ensure scrapers remain functional against rotating site structures.

## Tech Stack
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Scrapy](https://img.shields.io/badge/Scrapy-60A665?logo=scrapy&logoColor=white)
![Shell](https://img.shields.io/badge/Shell-4EAA25?logo=gnubash&logoColor=white)

- **Python/Scrapy**: Core crawling engine and pipeline management.
- **Bash**: Automation and setup scripts.
- **JSON/CSV**: Structured storage for aggregated leads.

## How I Built This / Challenges

### Managing Anti-Scraping Measures
Implementing user-agent rotation and request throttling to avoid IP bans while maintaining a high discovery rate.

### Title Normalization
Job titles are notoriously inconsistent. I built a mapping layer to group roles like "SWE", "Software Engineer", and "Full Stack Developer" into unified categories for better analysis.

## Quick Start

### Prerequisites
- Python 3.8+

### Installation & Run
```bash
# Clone the repository
git clone https://github.com/yourusername/antigravity-opencode.git
cd JobBoardAggregator

# Setup environment
./setup.sh

# Run the aggregator
./run.sh
```

### Usage
1. Configure target boards in `job_aggregator/spiders`.
2. Execute `run.sh` to trigger the crawl.
3. Review `analyze_jobs.py` for a summary of high-match opportunities.

## Project Structure
```
JobBoardAggregator/
├── job_aggregator/     # Scrapy project core
├── analyze_jobs.py     # Post-processing logic
├── run.sh              # Orchestration entry point
└── setup.sh            # Dependency manager
```

## Contributing
Support for LinkedIn and Indeed-specific parsers is currently being refined.

---