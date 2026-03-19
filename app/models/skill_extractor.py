# app/models/skill_extractor.py
import re
import numpy as np
from transformers import pipeline, AutoTokenizer, AutoModelForTokenClassification
from sentence_transformers import SentenceTransformer
import spacy
from typing import List, Dict, Set, Tuple
import nltk
from nltk.corpus import stopwords

class SkillExtractor:
    """Extract skills from resume text using BERT NER and skill databases"""
    
    def __init__(self):
        print("🔧 Initializing Skill Extractor...")
        
        # Load pre-trained NER model for skills
        try:
            self.ner_pipeline = pipeline(
                "ner", 
                model="dslim/bert-base-NER",
                aggregation_strategy="simple"
            )
            print("   ✅ BERT NER model loaded")
        except Exception as e:
            print(f"   ⚠️ NER model loading issue: {e}")
            self.ner_pipeline = None
        
        # Load sentence transformer for skill similarity
        try:
            self.similarity_model = SentenceTransformer('all-MiniLM-L6-v2')
            print("   ✅ Similarity model loaded")
        except Exception as e:
            print(f"   ⚠️ Similarity model issue: {e}")
            self.similarity_model = None
        
        # Load spaCy for text processing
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
        
        # Extended skill database
        self.skill_database = self._load_skill_database()
        
        # Technical skills by category
        self.skill_categories = self._load_skill_categories()
        
        print("✅ Skill Extractor initialized")
    
    def _load_skill_database(self) -> Set[str]:
        """Load comprehensive skill database"""
        skills = {
            # Programming Languages
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'ruby', 'php', 
            'swift', 'kotlin', 'go', 'rust', 'scala', 'perl', 'r', 'matlab', 'sql',
            
            # Web Technologies
            'html', 'css', 'react', 'angular', 'vue', 'node.js', 'express', 'django',
            'flask', 'spring', 'bootstrap', 'jquery', 'ajax', 'rest', 'graphql',
            
            # Data Science & ML
            'machine learning', 'deep learning', 'data science', 'artificial intelligence',
            'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'pandas', 'numpy',
            'matplotlib', 'seaborn', 'plotly', 'tableau', 'power bi',
            
            # Cloud & DevOps
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git', 'github',
            'gitlab', 'ci/cd', 'terraform', 'ansible', 'prometheus', 'grafana',
            
            # Databases
            'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch', 'oracle',
            'sqlite', 'cassandra', 'dynamodb', 'firebase',
            
            # Soft Skills
            'communication', 'teamwork', 'leadership', 'problem solving', 'critical thinking',
            'time management', 'project management', 'agile', 'scrum', 'presentation'
        }
        return skills
    
    def _load_skill_categories(self) -> Dict[str, List[str]]:
        """Load skills categorized by domain"""
        return {
            'Programming Languages': ['python', 'java', 'javascript', 'c++', 'c#', 'ruby', 'php', 'swift', 'kotlin', 'go', 'rust'],
            'Web Technologies': ['html', 'css', 'react', 'angular', 'vue', 'node.js', 'django', 'flask', 'spring'],
            'Data Science': ['machine learning', 'deep learning', 'tensorflow', 'pytorch', 'pandas', 'numpy', 'scikit-learn'],
            'Cloud & DevOps': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git', 'terraform'],
            'Databases': ['mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch'],
            'Soft Skills': ['communication', 'teamwork', 'leadership', 'problem solving', 'project management']
        }
    
    def extract_skills_bert(self, text: str) -> List[Dict]:
        """Extract skills using BERT NER"""
        if not self.ner_pipeline:
            return []
        
        # Truncate text if too long
        text = text[:5000]  # BERT has token limits
        
        try:
            entities = self.ner_pipeline(text)
            
            # Filter for skill-like entities (MISC category often contains skills)
            skills = []
            for entity in entities:
                if entity['entity_group'] in ['MISC', 'ORG']:
                    skill_text = entity['word'].lower()
                    # Clean the text
                    skill_text = re.sub(r'[^\w\s-]', '', skill_text)
                    
                    # Check if it's in our skill database or looks like a skill
                    if any(skill in skill_text for skill in self.skill_database) or len(skill_text) > 2:
                        skills.append({
                            'skill': skill_text,
                            'confidence': entity['score'],
                            'method': 'bert_ner'
                        })
            return skills
        except Exception as e:
            print(f"BERT NER error: {e}")
            return []
    
    def extract_skills_regex(self, text: str) -> List[str]:
        """Extract skills using regex pattern matching"""
        text_lower = text.lower()
        found_skills = set()
        
        # Check each skill in database
        for skill in self.skill_database:
            # Use word boundaries to match whole words
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                found_skills.add(skill)
        
        return list(found_skills)
    
    def extract_skills_spacy(self, text: str) -> List[str]:
        """Extract skills using spaCy POS tagging"""
        doc = self.nlp(text[:5000])
        skills = set()
        
        # Look for noun phrases that might be skills
        for chunk in doc.noun_chunks:
            chunk_text = chunk.text.lower().strip()
            
            # Check if this noun phrase matches any skill
            for skill in self.skill_database:
                if skill in chunk_text or chunk_text in skill:
                    skills.add(skill)
        
        return list(skills)
    
    def categorize_skills(self, skills: List[str]) -> Dict[str, List[str]]:
        """Categorize skills by domain"""
        categorized = {category: [] for category in self.skill_categories.keys()}
        categorized['Other'] = []
        
        for skill in skills:
            skill_lower = skill.lower()
            found = False
            
            for category, category_skills in self.skill_categories.items():
                if any(cat_skill in skill_lower for cat_skill in category_skills):
                    categorized[category].append(skill)
                    found = True
                    break
            
            if not found:
                categorized['Other'].append(skill)
        
        return categorized
    
    def extract_all_skills(self, text: str) -> Dict:
        """Extract skills using all methods and combine results"""
        print("   Extracting skills...")
        
        # Extract using different methods
        regex_skills = self.extract_skills_regex(text)
        spacy_skills = self.extract_skills_spacy(text)
        bert_skills = self.extract_skills_bert(text)
        
        # Combine and deduplicate
        all_skills = set(regex_skills + spacy_skills)
        
        # Add high confidence BERT skills
        for skill in bert_skills:
            if skill['confidence'] > 0.8:
                all_skills.add(skill['skill'])
        
        # Sort skills
        sorted_skills = sorted(list(all_skills))
        
        # Categorize skills
        categorized = self.categorize_skills(sorted_skills)
        
        # Count skills
        skill_count = len(sorted_skills)
        
        # Calculate experience level based on skill count
        if skill_count > 15:
            experience_level = "Senior"
        elif skill_count > 8:
            experience_level = "Mid-Level"
        else:
            experience_level = "Entry-Level"
        
        result = {
            'skills': sorted_skills,
            'skill_count': skill_count,
            'categorized_skills': categorized,
            'experience_level': experience_level,
            'top_skills': sorted_skills[:10]  # Top 10 skills
        }
        
        print(f"   ✅ Found {skill_count} unique skills")
        return result

# Test the skill extractor
if __name__ == "__main__":
    # Sample resume text
    sample_text = """
    Experienced software engineer with skills in Python, Java, and JavaScript.
    Proficient in machine learning using TensorFlow and PyTorch.
    Cloud platforms: AWS and Azure. Database experience with MySQL and MongoDB.
    Strong communication and leadership skills.
    """
    
    extractor = SkillExtractor()
    results = extractor.extract_all_skills(sample_text)
    
    print("\n📊 Extracted Skills:")
    print(f"Skills: {results['skills']}")
    print(f"Count: {results['skill_count']}")
    print(f"Level: {results['experience_level']}")
    print("\nCategorized Skills:")
    for category, skills in results['categorized_skills'].items():
        if skills:
            print(f"  {category}: {', '.join(skills[:3])}")