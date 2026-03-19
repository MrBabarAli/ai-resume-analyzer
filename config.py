# config.py
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    UPLOAD_FOLDER = os.path.join('app', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max upload
    ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}
    
    # OpenAI (optional)
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
    
    # Model settings
    BERT_MODEL = 'bert-base-uncased'
    NER_MODEL = 'dslim/bert-base-NER'  # Pre-trained NER model
    SIMILARITY_THRESHOLD = 0.5