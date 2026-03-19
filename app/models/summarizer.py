# app/models/summarizer.py
import os
from typing import Dict, Optional, List, Any, Union  # Fixed: Added List import
import requests
import json

# Try importing OpenAI (optional)
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# Try importing HuggingFace transformers
try:
    from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

class ResumeSummarizer:
    """Generate AI summaries of resumes using GPT or HuggingFace"""
    
    def __init__(self, api_key: Optional[str] = None, use_openai: bool = False):
        """
        Initialize summarizer
        
        Args:
            api_key: OpenAI API key (if using OpenAI)
            use_openai: Whether to use OpenAI (requires API key)
        """
        print("🔧 Initializing Resume Summarizer...")
        
        self.use_openai = use_openai and OPENAI_AVAILABLE
        self.use_huggingface = TRANSFORMERS_AVAILABLE and not self.use_openai
        
        if self.use_openai:
            # Setup OpenAI
            self.api_key = api_key or os.environ.get('OPENAI_API_KEY')
            if self.api_key:
                openai.api_key = self.api_key
                print("   ✅ Using OpenAI GPT for summarization")
            else:
                print("   ⚠️ No OpenAI API key found, falling back to HuggingFace")
                self.use_openai = False
                self.use_huggingface = TRANSFORMERS_AVAILABLE
        
        if self.use_huggingface:
            # Load HuggingFace summarization model
            try:
                print("   Loading HuggingFace summarization model...")
                self.summarizer = pipeline(
                    "summarization", 
                    model="facebook/bart-large-cnn",
                    device=-1  # Use CPU
                )
                print("   ✅ HuggingFace summarizer loaded")
            except Exception as e:
                print(f"   ⚠️ Failed to load HuggingFace model: {e}")
                self.use_huggingface = False
        
        if not self.use_openai and not self.use_huggingface:
            # Fallback to simple extractive summarization
            print("   ⚠️ Using fallback summarization (rule-based)")
        
        print("✅ Resume Summarizer initialized")
    
    def summarize_with_openai(self, text: str, max_words: int = 150) -> Dict[str, Any]:
        """Generate summary using OpenAI GPT"""
        if not self.api_key:
            return {'error': 'No OpenAI API key provided', 'summary': text[:500] + '...'}
        
        try:
            # Truncate text if too long (GPT has token limits)
            truncated = text[:3000] if len(text) > 3000 else text
            
            prompt = f"""
            Please provide a professional summary of this resume in {max_words} words or less.
            Highlight key skills, experience, and qualifications.
            
            Resume:
            {truncated}
            
            Professional Summary:
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a professional resume summarizer."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_words * 2,
                temperature=0.7
            )
            
            summary = response.choices[0].message.content.strip()
            
            return {
                'summary': summary,
                'method': 'OpenAI GPT-3.5',
                'word_count': len(summary.split()),
                'status': 'success'
            }
            
        except Exception as e:
            return {
                'error': str(e),
                'summary': self._fallback_summary(text),
                'method': 'fallback',
                'status': 'error'
            }
    
    def summarize_with_huggingface(self, text: str, max_length: int = 150) -> Dict[str, Any]:
        """Generate summary using HuggingFace transformers"""
        if not self.use_huggingface:
            return self._fallback_summary_dict(text)
        
        try:
            # Clean and truncate text
            clean_text = ' '.join(text.split())
            clean_text = clean_text[:1024] if len(clean_text) > 1024 else clean_text
            
            # Generate summary
            summary_result = self.summarizer(
                clean_text,
                max_length=max_length,
                min_length=30,
                do_sample=False
            )
            
            summary = summary_result[0]['summary_text']
            
            return {
                'summary': summary,
                'method': 'HuggingFace BART',
                'word_count': len(summary.split()),
                'status': 'success'
            }
            
        except Exception as e:
            print(f"HuggingFace summarization error: {e}")
            return self._fallback_summary_dict(text)
    
    def _fallback_summary(self, text: str, sentences: int = 3) -> str:
        """Simple extractive summarization as fallback"""
        import nltk
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt')
        
        from nltk.tokenize import sent_tokenize
        
        # Split into sentences
        sentences_list = sent_tokenize(text)
        
        if len(sentences_list) <= sentences:
            return text
        
        # Simple extractive summary: take first few sentences
        summary = ' '.join(sentences_list[:sentences])
        return summary
    
    def _fallback_summary_dict(self, text: str) -> Dict[str, Any]:
        """Return fallback summary as dictionary"""
        return {
            'summary': self._fallback_summary(text),
            'method': 'extractive (fallback)',
            'word_count': len(self._fallback_summary(text).split()),
            'status': 'fallback'
        }
    
    def summarize(self, 
                  text: str, 
                  resume_data: Optional[Dict[str, Any]] = None,
                  max_length: int = 150) -> Dict[str, Any]:
        """
        Main summarization method
        
        Args:
            text: Raw resume text
            resume_data: Parsed resume data (optional)
            max_length: Maximum summary length
            
        Returns:
            Dictionary with summary and metadata
        """
        print("   Generating resume summary...")
        
        # Choose summarization method
        if self.use_openai:
            result = self.summarize_with_openai(text, max_length)
        elif self.use_huggingface:
            result = self.summarize_with_huggingface(text, max_length)
        else:
            result = self._fallback_summary_dict(text)
        
        # Add resume metadata if provided
        if resume_data:
            result['personal_info'] = resume_data.get('personal_info', {})
            result['skill_count'] = len(resume_data.get('skills', []))
        
        print(f"   ✅ Summary generated ({result['method']})")
        return result
    
    def generate_skill_based_summary(self, 
                                     skills: List[str], 
                                     experience: str,
                                     max_length: int = 100) -> str:
        """Generate a summary focused on skills"""
        skill_text = ', '.join(skills[:10])
        
        if self.use_openai:
            prompt = f"""
            Create a brief professional summary highlighting these skills: {skill_text}
            
            Experience context: {experience[:500]}
            
            Summary:
            """
            
            try:
                response = openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a professional resume writer."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=100
                )
                return response.choices[0].message.content.strip()
            except:
                return f"Professional with expertise in {skill_text}"
        else:
            return f"Professional with expertise in {skill_text}"

# Test the summarizer
if __name__ == "__main__":
    print("\n📝 Testing Resume Summarizer...")
    
    # Sample resume text
    sample_text = """
    John Doe is a data scientist with 5 years of experience in machine learning and AI.
    He has worked at Tech Corp where he developed ML models for customer prediction.
    He is proficient in Python, TensorFlow, and SQL. He holds a Master's degree in Computer Science
    from Stanford University. He has published 3 research papers in top conferences.
    He is skilled in data visualization, statistical analysis, and deep learning.
    """
    
    # Initialize summarizer (will use fallback by default)
    summarizer = ResumeSummarizer()
    
    # Generate summary
    result = summarizer.summarize(sample_text, max_length=100)
    
    print(f"\n📊 Summary:")
    print(f"Method: {result['method']}")
    print(f"Word Count: {result['word_count']}")
    print(f"\n{result['summary']}")
    
    # Test with sample resume data
    sample_resume_data = {
        'personal_info': {'name': 'John Doe', 'email': 'john@email.com'},
        'skills': ['python', 'tensorflow', 'machine learning', 'sql']
    }
    
    enhanced = summarizer.summarize(sample_text, resume_data=sample_resume_data)
    print(f"\n📊 Enhanced Summary:")
    print(f"Personal Info: {enhanced.get('personal_info', {})}")
    print(f"Skill Count: {enhanced.get('skill_count', 0)}")