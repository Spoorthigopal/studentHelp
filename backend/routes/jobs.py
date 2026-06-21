
from flask import Blueprint, request, jsonify
from services.job_search_service import JobSearchService
from utils.decorators import require_auth
import logging

jobs_bp = Blueprint('jobs', __name__, url_prefix='/api/jobs')
logger = logging.getLogger(__name__)
job_service = JobSearchService()

@jobs_bp.route('/search', methods=['POST'])
@require_auth
def search_jobs():
    """Search for jobs"""
    try:
        data = request.get_json()
        query = data.get('query')
        location = data.get('location', '')
        
        jobs = job_service.scraper.search_jobs(query, location)
        
        return jsonify({
            'status': 'success',
            'count': len(jobs),
            'data': jobs
        }), 200
    except Exception as e:
        logger.error(f"Error searching jobs: {e}")
        return jsonify({'error': str(e)}), 500

@jobs_bp.route('/match-resume', methods=['POST'])
@require_auth
def match_resume():
    """Find jobs matching user resume"""
    try:
        data = request.get_json()
        resume_text = data.get('resume_text')
        location = data.get('location', '')
        
        if not resume_text:
            return jsonify({'error': 'Resume text required'}), 400
        
        # Extract skills from resume
        skills = job_service.extract_resume_skills(resume_text)
        
        # Find matching jobs
        jobs = job_service.find_matching_jobs(skills, location)
        
        # Rank jobs
        rankings = job_service.rank_jobs(resume_text, jobs)
        
        return jsonify({
            'status': 'success',
            'skills_extracted': skills,
            'matching_jobs_count': len(jobs),
            'top_jobs': jobs[:10],
            'rankings': rankings
        }), 200
    except Exception as e:
        logger.error(f"Error matching resume: {e}")
        return jsonify({'error': str(e)}), 500
