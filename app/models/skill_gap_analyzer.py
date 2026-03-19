# app/models/skill_gap_analyzer.py
import numpy as np
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer, util

class SkillGapAnalyzer:
    """Analyze skill gaps between current skills and target job"""
    
    def __init__(self):
        print("🔧 Initializing Skill Gap Analyzer...")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Job role requirements database (expand this)
        self.job_requirements = self._load_job_requirements()
        
        # Course recommendations database
        self.course_database = self._load_course_database()
        
        print("✅ Skill Gap Analyzer initialized")
    
    def _load_job_requirements(self) -> Dict[str, Dict]:
        """Load detailed job requirements for various roles"""
        return {
            'Data Scientist': {
                'required_skills': [
                    'python', 'sql', 'machine learning', 'statistics', 'pandas',
                    'numpy', 'scikit-learn', 'data visualization', 'communication'
                ],
                'preferred_skills': [
                    'tensorflow', 'pytorch', 'deep learning', 'spark', 'aws',
                    'tableau', 'nlp', 'computer vision'
                ],
                'education': 'Bachelor/Master in CS/Statistics/Math',
                'experience_years': 3,
                'certifications': ['AWS Certified Data Analytics', 'Google Data Analytics']
            },
            'Machine Learning Engineer': {
                'required_skills': [
                    'python', 'machine learning', 'tensorflow', 'pytorch', 'sql',
                    'docker', 'git', 'algorithms', 'data structures'
                ],
                'preferred_skills': [
                    'kubernetes', 'mlops', 'aws', 'spark', 'ci/cd', 'rest apis',
                    'distributed computing', 'model deployment'
                ],
                'education': 'Master/PhD in CS/AI/ML',
                'experience_years': 3,
                'certifications': ['TensorFlow Developer Certificate', 'AWS Machine Learning']
            },
            'Software Engineer': {
                'required_skills': [
                    'python', 'java', 'javascript', 'git', 'sql', 'rest apis',
                    'data structures', 'algorithms', 'problem solving'
                ],
                'preferred_skills': [
                    'docker', 'kubernetes', 'aws', 'mongodb', 'react', 'node.js',
                    'ci/cd', 'microservices', 'system design'
                ],
                'education': 'Bachelor in CS/Software Engineering',
                'experience_years': 2,
                'certifications': ['AWS Developer', 'Google Cloud Developer']
            },
            'Frontend Developer': {
                'required_skills': [
                    'html', 'css', 'javascript', 'react', 'git', 'responsive design',
                    'bootstrap', 'dom manipulation', 'browser devtools'
                ],
                'preferred_skills': [
                    'typescript', 'angular', 'vue', 'webpack', 'redux', 'next.js',
                    'ui/ux', 'testing', 'performance optimization'
                ],
                'education': 'Bachelor in CS/Design/related',
                'experience_years': 2,
                'certifications': ['Meta Frontend Developer', 'Google UX Design']
            },
            'Backend Developer': {
                'required_skills': [
                    'python', 'java', 'node.js', 'sql', 'rest apis', 'git',
                    'database design', 'api design', 'authentication'
                ],
                'preferred_skills': [
                    'docker', 'kubernetes', 'aws', 'mongodb', 'redis', 'microservices',
                    'graphql', 'message queues', 'security', 'scalability'
                ],
                'education': 'Bachelor in CS/related',
                'experience_years': 2,
                'certifications': ['AWS Developer', 'MongoDB Certification']
            },
            'DevOps Engineer': {
                'required_skills': [
                    'docker', 'kubernetes', 'jenkins', 'git', 'linux', 'bash',
                    'aws', 'ci/cd', 'monitoring', 'networking'
                ],
                'preferred_skills': [
                    'terraform', 'ansible', 'prometheus', 'grafana', 'elk stack',
                    'python', 'go', 'security', 'cloud architecture'
                ],
                'education': 'Bachelor in CS/IT/related',
                'experience_years': 3,
                'certifications': ['AWS DevOps', 'CKA', 'Terraform Associate']
            },
            'Data Analyst': {
                'required_skills': [
                    'sql', 'excel', 'python', 'data visualization', 'statistics',
                    'pandas', 'tableau', 'power bi', 'communication'
                ],
                'preferred_skills': [
                    'r', 'looker', 'google analytics', 'snowflake', 'etl',
                    'machine learning', 'storytelling', 'dashboard design'
                ],
                'education': 'Bachelor in CS/Statistics/Business',
                'experience_years': 2,
                'certifications': ['Google Data Analytics', 'Tableau Desktop Specialist']
            },
            'Product Manager': {
                'required_skills': [
                    'agile', 'scrum', 'product strategy', 'user research', 'analytics',
                    'communication', 'leadership', 'roadmapping', 'stakeholder management'
                ],
                'preferred_skills': [
                    'jira', 'confluence', 'figma', 'sql', 'a/b testing', 'market research',
                    'competitive analysis', 'product launch', 'p&l management'
                ],
                'education': 'Bachelor/MBA/related',
                'experience_years': 3,
                'certifications': ['Certified Scrum Product Owner', 'Google Project Management']
            }
        }
    
    def _load_course_database(self) -> Dict[str, List[Dict]]:
        """Load course recommendations for skills"""
        return {
            'python': [
                {'name': 'Python for Everyone', 'platform': 'Coursera', 'url': 'https://coursera.org/python', 'duration': '40 hours', 'level': 'Beginner'},
                {'name': 'Complete Python Bootcamp', 'platform': 'Udemy', 'url': 'https://udemy.com/python', 'duration': '60 hours', 'level': 'All Levels'}
            ],
            'machine learning': [
                {'name': 'Machine Learning by Andrew Ng', 'platform': 'Coursera', 'url': 'https://coursera.org/ml', 'duration': '60 hours', 'level': 'Beginner'},
                {'name': 'Applied Machine Learning', 'platform': 'edX', 'url': 'https://edx.org/ml', 'duration': '50 hours', 'level': 'Intermediate'}
            ],
            'tensorflow': [
                {'name': 'TensorFlow Developer Certificate', 'platform': 'DeepLearning.AI', 'url': 'https://tensorflow.org/certificate', 'duration': '80 hours', 'level': 'Intermediate'},
                {'name': 'TensorFlow for Beginners', 'platform': 'Udacity', 'url': 'https://udacity.com/tensorflow', 'duration': '40 hours', 'level': 'Beginner'}
            ],
            'docker': [
                {'name': 'Docker Mastery', 'platform': 'Udemy', 'url': 'https://udemy.com/docker', 'duration': '25 hours', 'level': 'Beginner'},
                {'name': 'Docker for Developers', 'platform': 'Pluralsight', 'url': 'https://pluralsight.com/docker', 'duration': '20 hours', 'level': 'Intermediate'}
            ],
            'kubernetes': [
                {'name': 'Kubernetes for Developers', 'platform': 'Linux Academy', 'url': 'https://linuxacademy.com/k8s', 'duration': '30 hours', 'level': 'Intermediate'},
                {'name': 'Certified Kubernetes Administrator', 'platform': 'Udemy', 'url': 'https://udemy.com/cka', 'duration': '50 hours', 'level': 'Advanced'}
            ],
            'aws': [
                {'name': 'AWS Solutions Architect', 'platform': 'AWS Training', 'url': 'https://aws.training', 'duration': '80 hours', 'level': 'Intermediate'},
                {'name': 'AWS for Beginners', 'platform': 'A Cloud Guru', 'url': 'https://acloud.guru/aws', 'duration': '40 hours', 'level': 'Beginner'}
            ],
            'sql': [
                {'name': 'SQL for Data Science', 'platform': 'Coursera', 'url': 'https://coursera.org/sql', 'duration': '30 hours', 'level': 'Beginner'},
                {'name': 'Advanced SQL', 'platform': 'Pluralsight', 'url': 'https://pluralsight.com/sql', 'duration': '25 hours', 'level': 'Advanced'}
            ],
            'javascript': [
                {'name': 'JavaScript: The Complete Guide', 'platform': 'Udemy', 'url': 'https://udemy.com/javascript', 'duration': '50 hours', 'level': 'Beginner'},
                {'name': 'Advanced JavaScript', 'platform': 'Frontend Masters', 'url': 'https://frontendmasters.com/js', 'duration': '30 hours', 'level': 'Advanced'}
            ],
            'react': [
                {'name': 'React - The Complete Guide', 'platform': 'Udemy', 'url': 'https://udemy.com/react', 'duration': '60 hours', 'level': 'Beginner'},
                {'name': 'Advanced React Patterns', 'platform': 'Frontend Masters', 'url': 'https://frontendmasters.com/react', 'duration': '20 hours', 'level': 'Advanced'}
            ],
            'communication': [
                {'name': 'Effective Communication', 'platform': 'LinkedIn Learning', 'url': 'https://linkedin.com/communication', 'duration': '10 hours', 'level': 'All Levels'},
                {'name': 'Business Communication', 'platform': 'Coursera', 'url': 'https://coursera.org/communication', 'duration': '20 hours', 'level': 'Beginner'}
            ]
        }
    
    def analyze_skill_gap(self, current_skills: List[str], target_role: str) -> Dict[str, Any]:
        """Analyze gap between current skills and target job requirements"""
        
        if target_role not in self.job_requirements:
            return {'error': f'Target role "{target_role}" not found in database'}
        
        requirements = self.job_requirements[target_role]
        required_skills = set(requirements['required_skills'])
        preferred_skills = set(requirements['preferred_skills'])
        current_skills_set = set([s.lower() for s in current_skills])
        
        # Find matching and missing skills
        matching_required = required_skills & current_skills_set
        missing_required = required_skills - current_skills_set
        
        matching_preferred = preferred_skills & current_skills_set
        missing_preferred = preferred_skills - current_skills_set
        
        # Calculate scores
        required_score = len(matching_required) / len(required_skills) * 100 if required_skills else 0
        preferred_score = len(matching_preferred) / len(preferred_skills) * 100 if preferred_skills else 0
        
        # Overall readiness score (required skills weighted more)
        overall_score = (required_score * 0.7) + (preferred_score * 0.3)
        
        # Determine readiness level
        if overall_score >= 80:
            readiness_level = "Excellent - You're ready to apply!"
        elif overall_score >= 60:
            readiness_level = "Good - Apply while learning missing skills"
        elif overall_score >= 40:
            readiness_level = "Fair - Focus on learning required skills"
        else:
            readiness_level = "Needs Improvement - Consider upskilling first"
        
        # Get course recommendations for missing skills
        course_recommendations = {}
        for skill in list(missing_required) + list(missing_preferred):
            if skill in self.course_database:
                course_recommendations[skill] = self.course_database[skill]
        
        result = {
            'target_role': target_role,
            'overall_score': round(overall_score, 1),
            'readiness_level': readiness_level,
            'required_skills': {
                'total': len(required_skills),
                'matching': list(matching_required),
                'missing': list(missing_required),
                'score': round(required_score, 1)
            },
            'preferred_skills': {
                'total': len(preferred_skills),
                'matching': list(matching_preferred),
                'missing': list(missing_preferred),
                'score': round(preferred_score, 1)
            },
            'education_required': requirements['education'],
            'experience_required': requirements['experience_years'],
            'certifications': requirements['certifications'],
            'course_recommendations': course_recommendations
        }
        
        return result
    
    def get_all_job_roles(self) -> List[str]:
        """Get list of all available job roles"""
        return list(self.job_requirements.keys())
    
    def find_similar_roles(self, current_skills: List[str], top_n: int = 5) -> List[Dict]:
        """Find job roles that match current skills"""
        
        current_skills_set = set([s.lower() for s in current_skills])
        role_scores = []
        
        for role, requirements in self.job_requirements.items():
            required_skills = set(requirements['required_skills'])
            preferred_skills = set(requirements['preferred_skills'])
            all_role_skills = required_skills | preferred_skills
            
            # Calculate match using embeddings for semantic similarity
            if len(current_skills_set) > 0 and len(all_role_skills) > 0:
                # Simple Jaccard similarity for now
                intersection = current_skills_set & all_role_skills
                union = current_skills_set | all_role_skills
                score = len(intersection) / len(union) * 100
                
                role_scores.append({
                    'role': role,
                    'match_score': round(score, 1),
                    'matching_skills': list(intersection),
                    'required_skills_count': len(required_skills),
                    'preferred_skills_count': len(preferred_skills)
                })
        
        # Sort by score
        role_scores.sort(key=lambda x: x['match_score'], reverse=True)
        
        return role_scores[:top_n]
    
    def generate_learning_path(self, missing_skills: List[str], time_available: str = '3 months') -> Dict:
        """Generate a learning path for missing skills"""
        
        # Prioritize skills
        skill_priorities = []
        for skill in missing_skills:
            if skill in self.course_database:
                courses = self.course_database[skill]
                # Estimate time needed (simplified)
                total_hours = sum([int(c['duration'].split()[0]) for c in courses if c['duration'].split()[0].isdigit()])
                skill_priorities.append({
                    'skill': skill,
                    'courses': courses,
                    'estimated_hours': total_hours,
                    'priority': 'High' if skill in ['python', 'sql', 'machine learning'] else 'Medium'
                })
        
        # Sort by priority
        priority_order = {'High': 1, 'Medium': 2, 'Low': 3}
        skill_priorities.sort(key=lambda x: priority_order.get(x['priority'], 4))
        
        total_hours = sum([s['estimated_hours'] for s in skill_priorities])
        
        return {
            'skills_to_learn': skill_priorities,
            'total_estimated_hours': total_hours,
            'timeline': time_available,
            'daily_commitment': f"{total_hours // 90} hours/day" if time_available == '3 months' else "Variable"
        }

# Test the analyzer
if __name__ == "__main__":
    analyzer = SkillGapAnalyzer()
    
    # Sample current skills
    current_skills = ['python', 'sql', 'pandas', 'numpy', 'git', 'communication']
    
    # Test gap analysis
    print("\n📊 Testing Skill Gap Analysis...")
    result = analyzer.analyze_skill_gap(current_skills, 'Data Scientist')
    
    print(f"Target Role: {result['target_role']}")
    print(f"Overall Score: {result['overall_score']}%")
    print(f"Readiness: {result['readiness_level']}")
    print(f"\nRequired Skills: {result['required_skills']['matching']}")
    print(f"Missing Required: {result['required_skills']['missing']}")
    
    # Test similar roles
    print("\n🎯 Similar Roles:")
    similar = analyzer.find_similar_roles(current_skills)
    for role in similar[:3]:
        print(f"  {role['role']}: {role['match_score']}% match")
    
    # Test learning path
    print("\n📚 Learning Path:")
    missing = result['required_skills']['missing'] + result['preferred_skills']['missing']
    path = analyzer.generate_learning_path(missing[:3])
    print(f"  Total hours: {path['total_estimated_hours']}")
    print(f"  Daily commitment: {path['daily_commitment']}")