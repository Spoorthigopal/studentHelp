
import logging
from services.rag_service import RAGService
from services.job_scraper import JobScraper
from config.ai_clients import AIClients
import json

logger = logging.getLogger(__name__)

class JobSearchService:
    def __init__(self):
        self.rag_service = RAGService()
        self.scraper = JobScraper()
        self.openai = AIClients.get_openai()
    
    def extract_resume_skills(self, resume_text):
        """Extract skills from resume using AI"""
        try:
            response = self.openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{
                    "role": "user",
                    "content": f"""Extract all technical and soft skills from this resume.
Return as JSON array of skills.

Resume:
{resume_text}

Return only valid JSON array like: ["Python", "React", "Leadership"]"""
                }],
                temperature=0.3
            )
            
            # Parse JSON from response
            content = response.choices[0].message.content
            # Clean markdown if present
            content = content.replace('```json', '').replace('```', '')
            skills = json.loads(content)
            return skills
        except Exception as e:
            logger.error(f"Error extracting skills: {e}")
            return []
    
    def find_matching_jobs(self, skills, location=""):
        """Find jobs matching resume skills"""
        try:
            # Search for each skill
            all_jobs = {}
            for skill in skills[:5]:  # Limit to 5 skills to avoid rate limiting
                jobs = self.scraper.search_jobs(skill, location)
                for job in jobs:
                    all_jobs[job['url']] = job
            
            logger.info(f"Found {len(all_jobs)} matching jobs")
            return list(all_jobs.values())
        except Exception as e:
            logger.error(f"Error finding jobs: {e}")
            return []
    
    def rank_jobs(self, resume_text, jobs):
        """Rank jobs based on resume fit"""
        try:
            job_list = "\n\n".join([
                f"{i+1}. {j['title']} at {j['company']}\n{j['description'][:200]}"
                for i, j in enumerate(jobs[:10])
            ])
            
            response = self.openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{
                    "role": "user",
                    "content": f"""Given this resume, rank these jobs from best to worst fit (1-{len(jobs)}).
Return as JSON with job_number and reason for each top 5.

Resume: {resume_text[:500]}

Jobs:
{job_list}

Return JSON like: [{{"job_number": 1, "reason": "..."}}]"""
                }],
                temperature=0.5
            )
            
            content = response.choices[0].message.content
            content = content.replace('```json', '').replace('```', '')
            rankings = json.loads(content)
            return rankings
        except Exception as e:
            logger.error(f"Error ranking jobs: {e}")
            return []
