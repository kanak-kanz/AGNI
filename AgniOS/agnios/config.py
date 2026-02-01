import os
from datetime import timedelta

class Config:
    # Use absolute path for DB to avoid issues
    BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    DB_PATH = os.path.join(BASE_DIR, 'data', 'agni_os.db')
    
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{DB_PATH}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = 'super-secret-key-agni-os' # Change in prod
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=7)
