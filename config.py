import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'campusatdesk_secret_key'
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:pinky%402005@localhost/campusatdesk'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'static', 'uploads', 'resumes')
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5MB max upload size
