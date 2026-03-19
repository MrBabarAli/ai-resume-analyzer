# app/models/resume_improver.py
import re
from typing import List, Dict, Any
import nltk
from nltk.corpus import stopwords
from collections import Counter

class ResumeImprover:
    """Analyze resume and provide improvement suggestions"""
    
    def __init__(self):
        print("🔧 Initializing Resume Improver...")
        
        # Download NLTK data if needed
        try:
            stopwords.words('english')
        except:
            nltk.download('stopwords')
            nltk.download('punkt')
        
        self.stop_words = set(stopwords.words('english'))
        
        # Action verbs for stronger resume language
        self.action_verbs = [
            'achieved', 'implemented', 'developed', 'led', 'managed', 'created',
            'designed', 'launched', 'increased', 'decreased', 'improved', 'reduced',
            'negotiated', 'coordinated', 'established', 'generated', 'spearheaded',
            'transformed', 'optimized', 'streamlined', 'mentored', 'trained'
        ]
        
        # Quantifiable keywords that impress recruiters
        self.quantifiable_keywords = [
            'increased', 'decreased', 'improved', 'reduced', 'saved', 'generated',
            'achieved', 'grew', 'boosted', 'delivered', 'managed', 'led',
            '%', 'million', 'billion', 'thousand', 'dollars', 'percent'
        ]
        
        print("✅ Resume Improver initialized")
    
    def analyze_resume_strength(self, parsed_data: Dict, skills_data: Dict) -> Dict[str, Any]:
        """Analyze resume strength and provide scores"""
        
        text = parsed_data.get('full_text', '')
        sections = parsed_data.get('sections_found', [])
        
        scores = {}
        suggestions = []
        
        # 1. Section Completeness Score
        required_sections = ['experience', 'education', 'skills']
        found_sections = [s for s in required_sections if s in sections]
        section_score = len(found_sections) / len(required_sections) * 100
        scores['section_completeness'] = round(section_score, 1)
        
        if len(found_sections) < len(required_sections):
            missing = set(required_sections) - set(found_sections)
            suggestions.append(f"Add missing section: {', '.join(missing)}")
        
        # 2. Contact Information Score
        contact = parsed_data.get('personal_info', {})
        contact_fields = [contact.get('email'), contact.get('phone'), contact.get('name')]
        contact_score = sum(1 for f in contact_fields if f) / 3 * 100
        scores['contact_info'] = round(contact_score, 1)
        
        if not contact.get('email'):
            suggestions.append("Add email address for recruiters to contact you")
        if not contact.get('phone'):
            suggestions.append("Add phone number for interview calls")
        
        # 3. Skills Presentation Score
        skill_count = skills_data.get('skill_count', 0)
        if skill_count > 15:
            skills_score = 100
        elif skill_count > 10:
            skills_score = 80
        elif skill_count > 5:
            skills_score = 60
        else:
            skills_score = 40
        scores['skills_presentation'] = skills_score
        
        if skill_count < 10:
            suggestions.append(f"Add more skills (currently {skill_count}, aim for 10-15)")
        
        # 4. Action Verbs Score
        words = text.lower().split()
        action_verb_count = sum(1 for verb in self.action_verbs if verb in text.lower())
        action_score = min(100, action_verb_count * 10)
        scores['action_verbs'] = action_score
        
        if action_verb_count < 5:
            suggestions.append("Use more action verbs (e.g., 'achieved', 'developed', 'led')")
        
        # 5. Quantifiable Achievements Score
        quant_count = sum(1 for kw in self.quantifiable_keywords if kw in text.lower())
        quant_score = min(100, quant_count * 15)
        scores['quantifiable_results'] = quant_score
        
        if quant_count < 3:
            suggestions.append("Add quantifiable achievements (e.g., 'increased sales by 20%')")
        
        # 6. Overall Score
        overall_score = sum(scores.values()) / len(scores)
        scores['overall'] = round(overall_score, 1)
        
        return {
            'scores': scores,
            'suggestions': suggestions[:10],  # Top 10 suggestions
            'strength_level': self._get_strength_level(overall_score)
        }
    
    def _get_strength_level(self, score: float) -> str:
        """Get resume strength level based on score"""
        if score >= 80:
            return "Excellent"
        elif score >= 60:
            return "Good"
        elif score >= 40:
            return "Fair"
        else:
            return "Needs Improvement"
    
    def generate_improvement_plan(self, scores: Dict, suggestions: List[str]) -> List[Dict]:
        """Generate prioritized improvement plan"""
        
        plan = []
        
        # Priority 1: Missing critical sections
        if any('Add missing section' in s for s in suggestions):
            plan.append({
                'priority': 'High',
                'category': 'Structure',
                'action': 'Complete all resume sections',
                'details': 'Ensure you have Experience, Education, and Skills sections',
                'time_estimate': '30 minutes'
            })
        
        # Priority 2: Contact info
        if scores.get('contact_info', 100) < 100:
            plan.append({
                'priority': 'High',
                'category': 'Contact',
                'action': 'Add complete contact information',
                'details': 'Include email, phone, and LinkedIn profile',
                'time_estimate': '10 minutes'
            })
        
        # Priority 3: Skills
        if scores.get('skills_presentation', 100) < 80:
            plan.append({
                'priority': 'High',
                'category': 'Skills',
                'action': 'Expand skills section',
                'details': 'Add both technical and soft skills, categorize them',
                'time_estimate': '20 minutes'
            })
        
        # Priority 4: Action verbs
        if scores.get('action_verbs', 100) < 60:
            plan.append({
                'priority': 'Medium',
                'category': 'Language',
                'action': 'Use stronger action verbs',
                'details': 'Replace weak verbs with powerful action words',
                'time_estimate': '45 minutes'
            })
        
        # Priority 5: Quantifiable results
        if scores.get('quantifiable_results', 100) < 50:
            plan.append({
                'priority': 'Medium',
                'category': 'Achievements',
                'action': 'Add quantifiable achievements',
                'details': 'Use numbers, percentages, and metrics',
                'time_estimate': '1 hour'
            })
        
        return plan
    
    def get_keyword_analysis(self, text: str, job_role: str = None) -> Dict:
        """Analyze keyword usage in resume"""
        
        # Common keywords by role (simplified)
        role_keywords = {
            'Data Scientist': ['machine learning', 'python', 'sql', 'statistics', 'analytics'],
            'Software Engineer': ['python', 'java', 'javascript', 'git', 'algorithms'],
            'Product Manager': ['agile', 'roadmap', 'stakeholder', 'strategy', 'launch'],
            'Marketing': ['seo', 'content', 'campaign', 'brand', 'analytics']
        }
        
        # Get keywords for the role or use default
        keywords = role_keywords.get(job_role, [
            'experience', 'skill', 'project', 'team', 'management',
            'developed', 'implemented', 'led', 'created', 'designed'
        ])
        
        # Analyze keyword frequency
        text_lower = text.lower()
        keyword_stats = []
        
        for keyword in keywords:
            count = text_lower.count(keyword)
            keyword_stats.append({
                'keyword': keyword,
                'count': count,
                'status': 'good' if count >= 2 else 'fair' if count >= 1 else 'missing'
            })
        
        # Calculate keyword density
        words = re.findall(r'\w+', text_lower)
        total_words = len(words)
        
        return {
            'keywords': keyword_stats,
            'total_keywords_found': sum(1 for k in keyword_stats if k['count'] > 0),
            'keyword_density': round(len(keyword_stats) / max(1, total_words) * 1000, 2),
            'missing_keywords': [k['keyword'] for k in keyword_stats if k['count'] == 0]
        }

# Test the improver
if __name__ == "__main__":
    improver = ResumeImprover()
    
    # Sample data
    parsed_data = {
        'full_text': 'Software engineer with experience in Python and Java. Led team of 5 developers.',
        'sections_found': ['experience', 'skills'],
        'personal_info': {'email': 'test@email.com', 'phone': None, 'name': 'John Doe'}
    }
    skills_data = {'skill_count': 8}
    
    results = improver.analyze_resume_strength(parsed_data, skills_data)
    print("\n📊 Resume Strength Analysis:")
    print(f"Overall Score: {results['scores']['overall']}%")
    print(f"Level: {results['strength_level']}")
    print("\nSuggestions:")
    for s in results['suggestions']:
        print(f"  • {s}")