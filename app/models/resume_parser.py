# app/models/resume_parser.py
import re
import nltk
from nltk.corpus import stopwords
import spacy

class ResumeParser:
    """Parse and extract information from resume text"""
    
    def __init__(self):
        """Initialize the parser with NLP models"""
        print("📄 Initializing Resume Parser...")
        
        # Load spaCy model
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            import subprocess
            subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
            self.nlp = spacy.load("en_core_web_sm")
        
        # Download NLTK data if needed
        try:
            stopwords.words('english')
        except:
            nltk.download('stopwords')
            nltk.download('punkt')
            nltk.download('wordnet')
        
        self.stop_words = set(stopwords.words('english'))
        
        # Common section headers in resumes
        self.section_patterns = {
            'education': r'(?i)(education|academic|qualifications?|degrees?)',
            'experience': r'(?i)(experience|work|employment|professional background|work history)',
            'skills': r'(?i)(skills?|technical skills?|core competencies|expertise)',
            'projects': r'(?i)(projects?|personal projects|academic projects)',
            'certifications': r'(?i)(certifications?|licenses?|credentials)',
            'languages': r'(?i)(languages?|spoken languages)',
            'summary': r'(?i)(summary|profile|objective|about me)'
        }
        
        print("✅ Resume Parser initialized")
    
    def extract_sections(self, text):
        """Extract different sections from resume text"""
        sections = {}
        lines = text.split('\n')
        current_section = 'other'
        section_content = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Check if this line is a section header
            found_section = None
            for section, pattern in self.section_patterns.items():
                if re.match(pattern, line) and len(line) < 50:  # Headers are usually short
                    found_section = section
                    break
            
            if found_section:
                # Save previous section
                if section_content:
                    sections[current_section] = '\n'.join(section_content)
                
                # Start new section
                current_section = found_section
                section_content = []
            else:
                section_content.append(line)
        
        # Save last section
        if section_content:
            sections[current_section] = '\n'.join(section_content)
        
        return sections
    
    def extract_email(self, text):
        """Extract email from text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        return emails[0] if emails else None
    
    def extract_phone(self, text):
        """Extract phone number from text"""
        phone_pattern = r'[\+\(]?[1-9][0-9 .\-\(\)]{8,}[0-9]'
        phones = re.findall(phone_pattern, text)
        return phones[0] if phones else None
    
    def extract_name(self, text):
        """Extract name using spaCy NER"""
        doc = self.nlp(text[:1000])  # Check first 1000 chars
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                return ent.text
        return None
    
    def extract_education(self, text):
        """Extract education details"""
        education_keywords = [
            'bachelor', 'master', 'phd', 'doctorate', 'b.sc', 'm.sc', 'b.tech', 'm.tech',
            'university', 'college', 'institute', 'school', 'degree', 'diploma'
        ]
        
        education_info = []
        lines = text.split('\n')
        
        for line in lines:
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in education_keywords):
                education_info.append(line.strip())
        
        return education_info[:10]  # Return first 10 matches
    
    def parse(self, text):
        """Main method to parse complete resume"""
        print("🔍 Parsing resume...")
        
        # Extract sections
        sections = self.extract_sections(text)
        
        # Extract personal info
        personal_info = {
            'name': self.extract_name(text),
            'email': self.extract_email(text),
            'phone': self.extract_phone(text)
        }
        
        # Extract education
        education = self.extract_education(sections.get('education', ''))
        
        # Get other sections
        summary = sections.get('summary', '')
        experience = sections.get('experience', '')
        skills_section = sections.get('skills', '')
        
        result = {
            'personal_info': personal_info,
            'summary': summary[:500] + '...' if len(summary) > 500 else summary,
            'education': education,
            'experience_preview': experience[:300] + '...' if len(experience) > 300 else experience,
            'skills_section': skills_section,
            'full_text': text,
            'sections_found': list(sections.keys())
        }
        
        print(f"✅ Resume parsed: Found {len(education)} education entries")
        return result

# Test the parser
if __name__ == "__main__":
    # Sample resume text
    sample_text = """
    John Doe
    john.doe@email.com
    (123) 456-7890

    SUMMARY
    Experienced software engineer with 5 years of experience in Python and AI.

    EDUCATION
    Bachelor of Science in Computer Science, Stanford University, 2018

    SKILLS
    Python, Machine Learning, NLP, Flask, PyTorch

    EXPERIENCE
    Senior Developer at Tech Corp (2020-2023)
    Developed AI applications using Python and deep learning.
    """
    
    parser = ResumeParser()
    result = parser.parse(sample_text)
    
    print("\n📊 Parsing Results:")
    for key, value in result.items():
        if key != 'full_text':
            print(f"{key}: {value}")