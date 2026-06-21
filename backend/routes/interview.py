
from flask import Blueprint, request, jsonify
from services.interview_coach_service import InterviewCoachService
from utils.decorators import require_auth
import logging

interview_bp = Blueprint('interview', __name__, url_prefix='/api/interview')
logger = logging.getLogger(__name__)
coach_service = InterviewCoachService()

@interview_bp.route('/questions', methods=['POST'])
@require_auth
def get_questions():
    """Get interview questions for a role"""
    try:
        data = request.get_json()
        questions = coach_service.generate_interview_questions(
            job_title=data.get('job_title'),
            company=data.get('company'),
            experience_level=data.get('experience_level', 'mid-level')
        )
        
        return jsonify({
            'status': 'success',
            'questions': questions
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@interview_bp.route('/evaluate', methods=['POST'])
@require_auth
def evaluate_answer():
    """Evaluate an interview answer"""
    try:
        data = request.get_json()
        evaluation = coach_service.evaluate_answer(
            question=data.get('question'),
            user_answer=data.get('user_answer')
        )
        
        return jsonify({
            'status': 'success',
            'evaluation': evaluation
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@interview_bp.route('/tips', methods=['POST'])
@require_auth
def get_tips():
    """Get interview tips"""
    try:
        data = request.get_json()
        tips = coach_service.provide_interview_tips(
            job_title=data.get('job_title'),
            company=data.get('company')
        )
        
        return jsonify({
            'status': 'success',
            'tips': tips
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
