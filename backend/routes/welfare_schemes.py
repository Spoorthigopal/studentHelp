
from flask import Blueprint, request, jsonify
from services.rag_service import RAGService
from utils.decorators import require_auth
import logging

welfare_bp = Blueprint('welfare', __name__, url_prefix='/api/welfare')
logger = logging.getLogger(__name__)
rag_service = RAGService()

@welfare_bp.route('/search', methods=['POST'])
@require_auth
def search_schemes():
    """Search welfare schemes using RAG"""
    try:
        data = request.get_json()
        query = data.get('query')
        
        if not query:
            return jsonify({'error': 'Query required'}), 400
        
        result = rag_service.rag_query(
            query=query,
            namespace="welfare_schemes",
            top_k=data.get('top_k', 5)
        )
        
        return jsonify({
            'status': 'success',
            'data': result
        }), 200
    except Exception as e:
        logger.error(f"Error searching welfare schemes: {e}")
        return jsonify({'error': str(e)}), 500

@welfare_bp.route('/list', methods=['GET'])
@require_auth
def list_schemes():
    """List all welfare schemes (paginated)"""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 10, type=int)
        
        # TODO: Implement database query with pagination
        
        return jsonify({
            'status': 'success',
            'data': [],
            'page': page,
            'limit': limit
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@welfare_bp.route('/recommend', methods=['POST'])
@require_auth
def recommend_schemes():
    """Get recommended schemes based on user profile"""
    try:
        data = request.get_json()
        user_profile = data.get('profile')  # Dict with eligibility info
        
        # Create profile-based query
        query = f"Welfare schemes for {user_profile}"
        
        result = rag_service.rag_query(
            query=query,
            namespace="welfare_schemes",
            top_k=data.get('top_k', 5)
        )
        
        return jsonify({
            'status': 'success',
            'data': result
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
