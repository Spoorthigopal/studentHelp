
from config.database import db
from datetime import datetime
from bcrypt import hashpw, gensalt, checkpw

class User(db.Model):
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    
    # Profile
    first_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100))
    profile_picture = db.Column(db.String(500))
    
    # Education
    institution = db.Column(db.String(255))
    major = db.Column(db.String(100))
    graduation_year = db.Column(db.Integer)
    
    # Professional
    resume_url = db.Column(db.String(500))
    skills = db.Column(db.JSON)  # List of skills
    
    # Account
    is_verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<User {self.email}>'
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = hashpw(
            password.encode('utf-8'),
            gensalt()
        ).decode('utf-8')
    
    def verify_password(self, password):
        """Verify password"""
        return checkpw(
            password.encode('utf-8'),
            self.password_hash.encode('utf-8')
        )
    
    def to_dict(self, include_email=False):
        """Convert to dict"""
        data = {
            'id': self.id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'institution': self.institution,
            'major': self.major,
            'graduation_year': self.graduation_year,
            'skills': self.skills or []
        }
        if include_email:
            data['email'] = self.email
        return data
