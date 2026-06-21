
import requests
import logging
import json
from datetime import datetime
from typing import List, Dict

logger = logging.getLogger(__name__)

class JobScraper:
    """
    Scrapes job listings from multiple sources.
    Using free APIs only.
    """
    
    # Free Job APIs (No authentication required)
    FREE_SOURCES = {
        'jobs_api': 'https://remotive.io/api/remote-jobs',  # Free
        'github_jobs': 'https://jobs.github.com/positions.json'  # Free
    }
    
    @staticmethod
    def fetch_from_remotive(query=""):
        """Fetch from Remotive.io API (Free)"""
        try:
            response = requests.get(
                JobScraper.FREE_SOURCES['jobs_api'],
                timeout=10
            )
            
            if response.status_code == 200:
                jobs = []
                for job in response.json()['jobs'][:50]:  # Limit to 50
                    jobs.append({
                        'title': job.get('title'),
                        'company': job.get('company_name'),
                        'description': job.get('description'),
                        'url': job.get('url'),
                        'location': 'Remote',
                        'type': job.get('job_type'),
                        'source': 'Remotive',
                        'posted_date': job.get('publication_date')
                    })
                return jobs
        except Exception as e:
            logger.error(f"Error fetching from Remotive: {e}")
        return []
    
    @staticmethod
    def fetch_from_github_jobs(query=""):
        """Fetch from GitHub Jobs API (Free)"""
        try:
            params = {'markdown': 'true'}
            if query:
                params['description'] = query
            
            response = requests.get(
                JobScraper.FREE_SOURCES['github_jobs'],
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                jobs = []
                for job in response.json()[:50]:
                    jobs.append({
                        'title': job.get('title'),
                        'company': job.get('company'),
                        'description': job.get('description'),
                        'url': job.get('url'),
                        'location': job.get('location'),
                        'type': job.get('type'),
                        'source': 'GitHub Jobs',
                        'posted_date': job.get('created_at')
                    })
                return jobs
        except Exception as e:
            logger.error(f"Error fetching from GitHub Jobs: {e}")
        return []
    
    @staticmethod
    def search_jobs(query, location="", job_type=""):
        """
        Search across all free sources
        """
        all_jobs = []
        
        # Fetch from Remotive
        all_jobs.extend(JobScraper.fetch_from_remotive(query))
        
        # Fetch from GitHub
        all_jobs.extend(JobScraper.fetch_from_github_jobs(query))
        
        # Filter by location if specified
        if location:
            all_jobs = [j for j in all_jobs if location.lower() in j['location'].lower()]
        
        # Filter by job type if specified
        if job_type:
            all_jobs = [j for j in all_jobs if job_type.lower() in j['type'].lower()]
        
        logger.info(f"Found {len(all_jobs)} jobs for query: {query}")
        return all_jobs
