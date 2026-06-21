
import os
from dotenv import load_dotenv
from flask_sqlalchemy import SQLAlchemy

load_dotenv()

# Database Configuration
SQLALCHEMY_CONFIG = {
    'SQLALCHEMY_DATABASE_URI': (
        f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
        f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
    ),
    'SQLALCHEMY_TRACK_MODIFICATIONS': False,
    'SQLALCHEMY_ECHO': os.getenv('FLASK_DEBUG') == 'True'
}

db = SQLAlchemy()

def init_db(app):
    """Initialize database with app"""
    app.config.update(SQLALCHEMY_CONFIG)
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
    
    return db
