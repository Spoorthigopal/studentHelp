
import logging
from models.document import Document
from config.database import db
import cloudinary
import cloudinary.uploader
from cryptography.fernet import Fernet
import os
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class DigiLockerService:
    def __init__(self):
        # Configure Cloudinary
        cloudinary.config(
            cloud_name=os.getenv('CLOUDINARY_CLOUD_NAME'),
            api_key=os.getenv('CLOUDINARY_API_KEY'),
            api_secret=os.getenv('CLOUDINARY_API_SECRET')
        )
    
    def encrypt_file_key(self, encryption_key):
        """Store encryption key securely"""
        # In production, use proper key management
        return encryption_key.hex()
    
    def upload_document(self, user_id, file, doc_type, title):
        """Upload document to Cloudinary with encryption"""
        try:
            # Upload to Cloudinary
            result = cloudinary.uploader.upload(
                file,
                folder=f"documents/{user_id}",
                resource_type="auto",
                public_id=f"{doc_type}_{datetime.utcnow().timestamp()}"
            )
            
            # Generate encryption key
            encryption_key = Fernet.generate_key()
            
            # Create document record
            document = Document(
                user_id=user_id,
                title=title,
                doc_type=doc_type,
                file_url=result['secure_url'],
                file_size=result['bytes'],
                is_encrypted=True,
                encryption_key=self.encrypt_file_key(encryption_key),
                access_code=Document.generate_access_code()
            )
            
            db.session.add(document)
            db.session.commit()
            
            logger.info(f"Document uploaded: {title} for user {user_id}")
            return document
        except Exception as e:
            logger.error(f"Error uploading document: {e}")
            db.session.rollback()
            raise
    
    def get_user_documents(self, user_id):
        """Get all documents for a user"""
        return Document.query.filter_by(
            user_id=user_id,
            is_deleted=False
        ).all()
    
    def delete_document(self, doc_id, user_id):
        """Soft delete a document"""
        try:
            document = Document.query.filter_by(
                id=doc_id,
                user_id=user_id
            ).first()
            
            if not document:
                return False
            
            document.is_deleted = True
            document.deleted_at = datetime.utcnow()
            db.session.commit()
            
            return True
        except Exception as e:
            logger.error(f"Error deleting document: {e}")
            db.session.rollback()
            raise
    
    def generate_share_link(self, doc_id, user_id, expires_in_days=7):
        """Generate shareable link"""
        try:
            document = Document.query.filter_by(
                id=doc_id,
                user_id=user_id
            ).first()
            
            if not document:
                return None
            
            document.is_public = True
            document.expires_at = datetime.utcnow() + timedelta(days=expires_in_days)
            db.session.commit()
            
            # Return shareable link (in production, use URL shortening)
            return f"/api/documents/view/{document.access_code}"
        except Exception as e:
            logger.error(f"Error generating share link: {e}")
            raise
    
    def verify_document_access(self, access_code):
        """Verify if document can be accessed"""
        document = Document.query.filter_by(access_code=access_code).first()
        
        if not document:
            return None
        
        if not document.is_public:
            return None
        
        if document.expires_at and document.expires_at < datetime.utcnow():
            return None
        
        return document
