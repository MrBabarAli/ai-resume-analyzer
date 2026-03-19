# app/utils/file_handler.py
import os
import PyPDF2
import pdfplumber
from werkzeug.utils import secure_filename
from flask import current_app

class FileHandler:
    """Handle file uploads and text extraction"""
    
    ALLOWED_EXTENSIONS = {'pdf', 'txt', 'docx'}
    
    @staticmethod
    def allowed_file(filename):
        """Check if file extension is allowed"""
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in FileHandler.ALLOWED_EXTENSIONS
    
    @staticmethod
    def extract_text_from_pdf(filepath):
        """Extract text from PDF file"""
        text = ""
        try:
            # Try pdfplumber first (better formatting)
            with pdfplumber.open(filepath) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            # If pdfplumber fails, try PyPDF2
            if not text.strip():
                with open(filepath, 'rb') as file:
                    reader = PyPDF2.PdfReader(file)
                    for page in reader.pages:
                        text += page.extract_text() + "\n"
                        
        except Exception as e:
            print(f"Error extracting PDF: {e}")
            
        return text
    
    @staticmethod
    def extract_text_from_txt(filepath):
        """Extract text from TXT file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            # Try different encoding
            with open(filepath, 'r', encoding='latin-1') as file:
                return file.read()
    
    @staticmethod
    def save_uploaded_file(file):
        """Save uploaded file and return path"""
        filename = secure_filename(file.filename)
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        return filepath, filename
    
    @staticmethod
    def extract_text(filepath):
        """Extract text based on file extension"""
        ext = filepath.rsplit('.', 1)[1].lower() if '.' in filepath else ''
        
        if ext == 'pdf':
            return FileHandler.extract_text_from_pdf(filepath)
        elif ext == 'txt':
            return FileHandler.extract_text_from_txt(filepath)
        else:
            return None