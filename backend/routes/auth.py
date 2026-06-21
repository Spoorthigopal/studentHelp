
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from services.auth_service import AuthService
import logging
import os

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')
logger = logging.getLogger(__name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register new user"""
    try:
        data = request.get_json()
        
        required = ['email', 'password', 'first_name', 'last_name']
        if not all(k in data for k in required):
            return jsonify({'error': 'Missing required fields'}), 400
        
        user, error = AuthService.register(
            email=data['email'],
            password=data['password'],
            first_name=data['first_name'],
            last_name=data['last_name']
        )
        
        if error:
            return jsonify({'error': error}), 400
        
        # Create JWT token
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'status': 'success',
            'access_token': access_token,
            'user': user.to_dict(include_email=True)
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login user"""
    try:
        data = request.get_json()
        
        if not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password required'}), 400
        
        user, error = AuthService.login(
            email=data['email'],
            password=data['password']
        )
        
        if error:
            return jsonify({'error': error}), 401
        
        # Create JWT token
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'status': 'success',
            'access_token': access_token,
            'user': user.to_dict(include_email=True)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get current user profile"""
    try:
        user_id = get_jwt_identity()
        from models.user import User
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'status': 'success',
            'user': user.to_dict(include_email=True)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """Update user profile"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        success = AuthService.update_profile(user_id, **data)
        
        if not success:
            return jsonify({'error': 'Update failed'}), 400
        
        return jsonify({
            'status': 'success',
            'message': 'Profile updated'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
