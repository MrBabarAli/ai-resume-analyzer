# app/models/job_matcher.py
import numpy as np
from sentence_transformers import SentenceTransformer, util
from typing import List, Dict, Tuple
import re

class JobMatcher:
    """Match resume skills with job descriptions"""
    
    def __init__(self):
        print("🔧 Initializing Job Matcher...")
        
        # Load sentence transformer for similarity
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Common job roles and their required skills
        self.job_roles = self._load_job_roles()
        
        print("✅ Job Matcher initialized")
    
    def _load_job_roles(self) -> Dict[str, List[str]]:
        """Load common job roles and required skills"""
        return {
            'Data Scientist': [
                'python', 'r', 'sql', 'machine learning', 'statistics', 'pandas', 
                'numpy', 'scikit-learn', 'tensorflow', 'data visualization', 'tableau'
            ],
            'Machine Learning Engineer': [
                'python', 'tensorflow', 'pytorch', 'keras', 'docker', 'kubernetes',
                'aws', 'mlops', 'ci/cd', 'sql', 'data pipelines'
            ],
            'Software Engineer': [
                'python', 'java', 'javascript', 'c++', 'git', 'docker', 'rest apis',
                'sql', 'data structures', 'algorithms', 'agile'
            ],
            'Frontend Developer': [
                'html', 'css', 'javascript', 'react', 'angular', 'vue', 'typescript',
                'webpack', 'responsive design', 'ui/ux', 'git'
            ],
            'Backend Developer': [
                'python', 'java', 'node.js', 'sql', 'mongodb', 'redis', 'docker',
                'rest apis', 'microservices', 'aws', 'git'
            ],
            'DevOps Engineer': [
                'docker', 'kubernetes', 'jenkins', 'aws', 'azure', 'terraform',
                'ansible', 'ci/cd', 'linux', 'python', 'bash', 'monitoring'
            ],
            'Data Analyst': [
                'sql', 'excel', 'python', 'r', 'tableau', 'power bi', 'statistics',
                'data visualization', 'pandas', 'communication'
            ],
            'Product Manager': [
                'agile', 'scrum', 'product strategy', 'roadmapping', 'user research',
                'analytics', 'communication', 'leadership', 'stakeholder management'
            ]
        }
    
    def compute_similarity(self, resume_skills: List[str], job_skills: List[str]) -> float:
        """Compute similarity between resume skills and job requirements"""
        if not resume_skills or not job_skills:
            return 0.0
        
        # Convert skills to embeddings
        resume_embeddings = self.model.encode(resume_skills, convert_to_tensor=True)
        job_embeddings = self.model.encode(job_skills, convert_to_tensor=True)
        
        # Compute cosine similarity
        cosine_scores = util.cos_sim(resume_embeddings, job_embeddings)
        
        # Get maximum similarity for each resume skill
        max_scores = cosine_scores.max(dim=1)[0]
        
        # Calculate weighted score
        similarity_score = max_scores.mean().item()
        
        return round(similarity_score, 3)
    
    def match_with_job_roles(self, skills: List[str]) -> List[Dict]:
        """Match resume skills with predefined job roles"""
        matches = []
        
        for role, required_skills in self.job_roles.items():
            # Calculate match score
            score = self.compute_similarity(skills, required_skills)
            
            # Find matching skills
            matching_skills = set(skills) & set(required_skills)
            missing_skills = set(required_skills) - set(skills)
            
            # Calculate match percentage
            if required_skills:
                match_percentage = len(matching_skills) / len(required_skills) * 100
            else:
                match_percentage = 0
            
            matches.append({
                'role': role,
                'similarity_score': score,
                'match_percentage': round(match_percentage, 1),
                'matching_skills': list(matching_skills)[:10],
                'missing_skills': list(missing_skills)[:10],
                'total_required': len(required_skills),
                'total_matched': len(matching_skills)
            })
        
        # Sort by similarity score
        matches.sort(key=lambda x: x['similarity_score'], reverse=True)
        return matches
    
    def match_with_custom_job(self, skills: List[str], job_description: str) -> Dict:
        """Match resume with a custom job description"""
        
        # Extract skills from job description (simple version)
        # In production, you'd use the skill extractor here
        job_skills = self._extract_skills_from_text(job_description)
        
        # Calculate similarity
        score = self.compute_similarity(skills, job_skills)
        
        # Find matching and missing skills
        skills_set = set(skills)
        job_skills_set = set(job_skills)
        
        matching_skills = skills_set & job_skills_set
        missing_skills = job_skills_set - skills_set
        extra_skills = skills_set - job_skills_set
        
        return {
            'similarity_score': score,
            'matching_skills': list(matching_skills),
            'missing_skills': list(missing_skills),
            'extra_skills': list(extra_skills),
            'match_percentage': round(len(matching_skills) / len(job_skills_set) * 100 if job_skills_set else 0, 1)
        }
    
    def _extract_skills_from_text(self, text: str) -> List[str]:
        """Simple skill extraction from job description"""
        # This is a simplified version - in production use the SkillExtractor class
        common_skills = [
            'python', 'java', 'javascript', 'sql', 'aws', 'docker', 'kubernetes',
            'react', 'angular', 'node.js', 'machine learning', 'tensorflow',
            'pytorch', 'pandas', 'numpy', 'git', 'agile', 'scrum', 'leadership'
        ]
        
        found_skills = []
        text_lower = text.lower()
        
        for skill in common_skills:
            if skill in text_lower:
                found_skills.append(skill)
        
        return found_skills
    
    def get_recommendations(self, skills: List[str]) -> Dict:
        """Get job recommendations and skill gap analysis"""
        
        # Match with job roles
        role_matches = self.match_with_job_roles(skills)
        best_match = role_matches[0] if role_matches else None
        
        # Generate recommendations
        recommendations = {
            'best_fit_role': best_match['role'] if best_match else None,
            'best_fit_score': best_match['similarity_score'] if best_match else 0,
            'all_matches': role_matches[:5],  # Top 5 matches
            'skill_gaps': best_match['missing_skills'] if best_match else [],
            'recommended_courses': self._get_course_recommendations(best_match['missing_skills'] if best_match else [])
        }
        
        return recommendations
    
    def _get_course_recommendations(self, missing_skills: List[str]) -> List[Dict]:
        """Generate course recommendations for missing skills"""
        courses = {
            'python': {'name': 'Python for Everyone', 'platform': 'Coursera', 'url': 'https://coursera.org/python'},
            'java': {'name': 'Java Programming Masterclass', 'platform': 'Udemy', 'url': 'https://udemy.com/java'},
            'machine learning': {'name': 'Machine Learning by Andrew Ng', 'platform': 'Coursera', 'url': 'https://coursera.org/ml'},
            'tensorflow': {'name': 'TensorFlow Developer Certificate', 'platform': 'TensorFlow', 'url': 'https://tensorflow.org/certificate'},
            'aws': {'name': 'AWS Certified Solutions Architect', 'platform': 'AWS Training', 'url': 'https://aws.training'},
            'docker': {'name': 'Docker Mastery', 'platform': 'Udemy', 'url': 'https://udemy.com/docker'},
            'kubernetes': {'name': 'Kubernetes for Developers', 'platform': 'Linux Academy', 'url': 'https://linuxacademy.com/k8s'}
        }
        
        recommendations = []
        for skill in missing_skills[:5]:  # Top 5 missing skills
            if skill in courses:
                recommendations.append(courses[skill])
            else:
                recommendations.append({
                    'name': f'Learn {skill.title()}',
                    'platform': 'Various Platforms',
                    'url': f'https://www.google.com/search?q=learn+{skill}'
                })
        
        return recommendations

# Test the job matcher
if __name__ == "__main__":
    matcher = JobMatcher()
    
    # Sample resume skills
    resume_skills = ['python', 'machine learning', 'tensorflow', 'pandas', 'sql', 'docker']
    
    print("\n📊 Testing Job Matcher...")
    
    # Match with job roles
    matches = matcher.match_with_job_roles(resume_skills)
    
    print("\n🎯 Job Role Matches:")
    for i, match in enumerate(matches[:3], 1):
        print(f"\n{i}. {match['role']}")
        print(f"   Similarity Score: {match['similarity_score']}")
        print(f"   Match Percentage: {match['match_percentage']}%")
        print(f"   Matching Skills: {', '.join(match['matching_skills'][:5])}")
        print(f"   Missing Skills: {', '.join(match['missing_skills'][:5])}")
    
    # Get recommendations
    recommendations = matcher.get_recommendations(resume_skills)
    print(f"\n💡 Best Fit Role: {recommendations['best_fit_role']}")
    print(f"   Score: {recommendations['best_fit_score']}")
    print(f"   Recommended Courses: {len(recommendations['recommended_courses'])}")