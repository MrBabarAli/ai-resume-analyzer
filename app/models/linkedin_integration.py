# app/models/linkedin_integration.py
import re
from typing import Dict, List, Any

class LinkedInHelper:
    """Helper for LinkedIn profile optimization"""
    
    def __init__(self):
        print("🔧 Initializing LinkedIn Helper...")
        
        # LinkedIn headline templates
        self.headline_templates = {
            'Data Scientist': "Data Scientist | ML Engineer | Turning Data into Insights",
            'Software Engineer': "Software Engineer | Full Stack Developer | Problem Solver",
            'Product Manager': "Product Manager | Driving Innovation | User-Centric Solutions",
            'Marketing': "Marketing Professional | Brand Strategy | Growth Hacker",
            'default': "Professional | Problem Solver | Continuous Learner"
        }
        
        # LinkedIn summary tips
        self.summary_tips = [
            "Start with a strong opening statement",
            "Highlight your unique value proposition",
            "Include keywords recruiters search for",
            "Showcase your biggest achievements",
            "End with a call to action"
        ]
        
        print("✅ LinkedIn Helper initialized")
    
    def generate_headline(self, role: str, skills: List[str]) -> str:
        """Generate optimized LinkedIn headline"""
        
        # Get template based on role
        template = self.headline_templates.get(role, self.headline_templates['default'])
        
        # Add top skill if available
        if skills and len(skills) > 0:
            template = f"{skills[0].title()} Specialist | " + template
        
        return template
    
    def generate_summary_template(self, parsed_data: Dict, skills: List[str]) -> str:
        """Generate LinkedIn summary template"""
        
        name = parsed_data.get('personal_info', {}).get('name', 'Professional')
        top_skills = ', '.join(skills[:5]) if skills else 'various skills'
        
        template = f"""Hi, I'm {name}, a passionate professional with expertise in {top_skills}.

✨ What I bring to the table:
• [Add your biggest achievement here]
• [Add another key achievement here]
• [Add a third achievement here]

💡 My approach:
I believe in [your professional philosophy]. I'm passionate about [what drives you].

🏆 Key accomplishments:
• [Quantifiable achievement #1]
• [Quantifiable achievement #2]
• [Quantifiable achievement #3]

🔍 Currently seeking opportunities in [target role/industry].

Let's connect and create something amazing together!"""
        
        return template
    
    def analyze_profile_strength(self, profile_data: Dict) -> Dict:
        """Analyze LinkedIn profile strength"""
        
        scores = {}
        suggestions = []
        
        # Check profile photo
        if profile_data.get('has_photo'):
            scores['photo'] = 100
        else:
            scores['photo'] = 0
            suggestions.append("Add a professional profile photo")
        
        # Check headline
        headline = profile_data.get('headline', '')
        if len(headline) > 50:
            scores['headline'] = 100
        elif len(headline) > 30:
            scores['headline'] = 70
        elif headline:
            scores['headline'] = 50
        else:
            scores['headline'] = 0
            suggestions.append("Add a compelling headline")
        
        # Check summary
        summary = profile_data.get('summary', '')
        if len(summary) > 500:
            scores['summary'] = 100
        elif len(summary) > 200:
            scores['summary'] = 70
        elif summary:
            scores['summary'] = 50
        else:
            scores['summary'] = 0
            suggestions.append("Add a professional summary")
        
        # Check experience
        experience_count = profile_data.get('experience_count', 0)
        if experience_count >= 3:
            scores['experience'] = 100
        elif experience_count >= 2:
            scores['experience'] = 70
        elif experience_count >= 1:
            scores['experience'] = 50
        else:
            scores['experience'] = 0
            suggestions.append("Add your work experience")
        
        # Check skills
        skill_count = profile_data.get('skill_count', 0)
        if skill_count >= 10:
            scores['skills'] = 100
        elif skill_count >= 5:
            scores['skills'] = 70
        elif skill_count >= 3:
            scores['skills'] = 50
        else:
            scores['skills'] = 0
            suggestions.append("Add more skills to your profile")
        
        # Overall score
        overall = sum(scores.values()) / len(scores) if scores else 0
        
        return {
            'scores': scores,
            'overall': round(overall, 1),
            'suggestions': suggestions[:5],
            'strength': self._get_strength_label(overall)
        }
    
    def _get_strength_label(self, score: float) -> str:
        """Get strength label based on score"""
        if score >= 80:
            return "All-Star"
        elif score >= 60:
            return "Strong"
        elif score >= 40:
            return "Intermediate"
        else:
            return "Beginner"
    
    def get_networking_tips(self) -> List[str]:
        """Get LinkedIn networking tips"""
        return [
            "Connect with at least 5 people in your target industry weekly",
            "Personalize connection requests with a brief note",
            "Share relevant content and insights regularly",
            "Engage with posts from your network",
            "Join industry-specific LinkedIn groups",
            "Follow companies you're interested in",
            "Ask for recommendations from colleagues"
        ]
    
    def get_job_search_tips(self) -> List[str]:
        """Get job search tips for LinkedIn"""
        return [
            "Set your profile to 'Open to Work' (visible to recruiters only)",
            "Use Boolean search for better job finding",
            "Follow company pages you're interested in",
            "Set up job alerts for your target roles",
            "Research companies before applying",
            "Connect with recruiters at target companies",
            "Engage with company content to get noticed"
        ]

# Test the helper
if __name__ == "__main__":
    helper = LinkedInHelper()
    
    # Test headline generation
    headline = helper.generate_headline("Data Scientist", ["python", "sql", "machine learning"])
    print(f"📝 Generated Headline: {headline}")
    
    # Test profile analysis
    profile = {
        'has_photo': True,
        'headline': 'Data Scientist at Tech Corp',
        'summary': 'Experienced data scientist...',
        'experience_count': 3,
        'skill_count': 12
    }
    analysis = helper.analyze_profile_strength(profile)
    print(f"\n📊 Profile Strength: {analysis['overall']}% - {analysis['strength']}")