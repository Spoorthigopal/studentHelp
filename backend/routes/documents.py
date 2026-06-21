
from flask import Blueprint, request, jsonify, send_from_directory
from services.digilocker_service import DigiLockerService
from utils.decorators import require_auth
from werkzeug.utils import secure_filename
import logging

documents_bp = Blueprint('documents', __name__, url_prefix='/api/documents')
logger = logging.getLogger(__name__)
locker_service = DigiLockerService()

ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png', 'zip'}

@documents_bp.route('/upload', methods=['POST'])
@require_auth
def upload_document():
    """Upload a document"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        doc_type = request.form.get('doc_type', 'other')
        title = request.form.get('title', file.filename)
        
        # Validate file
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed'}), 400
        
        # Upload
        document = locker_service.upload_document(
            user_id=request.user_id,
            file=file,
            doc_type=doc_type,
            title=title
        )
        
        return jsonify({
            'status': 'success',
            'document': {
                'id': document.id,
                'title': document.title,
                'type': document.doc_type,
                'uploaded_at': document.uploaded_at.isoformat()
            }
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@documents_bp.route('/list', methods=['GET'])
@require_auth
def list_documents():
    """List user's documents"""
    try:
        documents = locker_service.get_user_documents(request.user_id)
        
        return jsonify({
            'status': 'success',
            'count': len(documents),
            'documents': [{
                'id': d.id,
                'title': d.title,
                'type': d.doc_type,
                'size': d.file_size,
                'uploaded_at': d.uploaded_at.isoformat(),
                'is_shared': d.is_public
            } for d in documents]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@documents_bp.route('/<int:doc_id>/delete', methods=['DELETE'])
@require_auth
def delete_document(doc_id):
    """Delete a document"""
    try:
        success = locker_service.delete_document(doc_id, request.user_id)
        
        if not success:
            return jsonify({'error': 'Document not found'}), 404
        
        return jsonify({'status': 'success'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@documents_bp.route('/<int:doc_id>/share', methods=['POST'])
@require_auth
def share_document(doc_id):
    """Generate share link for a document"""
    try:
        data = request.get_json()
        days = data.get('expires_in_days', 7)
        
        link = locker_service.generate_share_link(doc_id, request.user_id, days)
        
        if not link:
            return jsonify({'error': 'Document not found'}), 404
        
        return jsonify({
            'status': 'success',
            'share_link': link
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@documents_bp.route('/view/<access_code>', methods=['GET'])
def view_shared_document(access_code):
    """View shared document (no auth required)"""
    try:
        document = locker_service.verify_document_access(access_code)
        
        if not document:
            return jsonify({'error': 'Document not found or access expired'}), 404
        
        return jsonify({
            'status': 'success',
            'document': {
                'title': document.title,
                'url': document.file_url,
                'type': document.doc_type,
                'expires_at': document.expires_at.isoformat() if document.expires_at else None
            }
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
