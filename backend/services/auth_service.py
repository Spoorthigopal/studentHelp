
from models.user import User
from config.database import db
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class AuthService:
    @staticmethod
    def register(email, password, first_name, last_name):
        """Register new user"""
        try:
            # Check if user exists
            if User.query.filter_by(email=email).first():
                return None, "Email already registered"
            
            # Create user
            user = User(
                email=email,
                first_name=first_name,
                last_name=last_name
            )
            user.set_password(password)
            
            db.session.add(user)
            db.session.commit()
            
            logger.info(f"User registered: {email}")
            return user, None
        except Exception as e:
            logger.error(f"Registration error: {e}")
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def login(email, password):
        """Authenticate user"""
        try:
            user = User.query.filter_by(email=email).first()
            
            if not user or not user.verify_password(password):
                return None, "Invalid email or password"
            
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            logger.info(f"User logged in: {email}")
            return user, None
        except Exception as e:
            logger.error(f"Login error: {e}")
            return None, str(e)
    
    @staticmethod
    def update_profile(user_id, **kwargs):
        """Update user profile"""
        try:
            user = User.query.get(user_id)
            if not user:
                return False
            
            allowed_fields = ['first_name', 'last_name', 'institution', 
                            'major', 'graduation_year', 'skills', 'resume_url']
            
            for key, value in kwargs.items():
                if key in allowed_fields:
                    setattr(user, key, value)
            
            db.session.commit()
            return True
        except Exception as e:
            logger.error(f"Profile update error: {e}")
            db.session.rollback()
            return False
