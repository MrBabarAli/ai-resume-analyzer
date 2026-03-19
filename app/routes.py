from flask import render_template, request, flash, redirect, url_for, session
from app.utils.file_handler import FileHandler
from app.models.resume_parser import ResumeParser
from app.models.resume_improver import ResumeImprover
from app.models.linkedin_integration import LinkedInHelper
from app.models.skill_extractor import SkillExtractor
from app.models.job_matcher import JobMatcher
from app.models.summarizer import ResumeSummarizer
from app.models.skill_gap_analyzer import SkillGapAnalyzer
import os
import json

def init_app(app):
    # Initialize models (lazy loading)
    parser = None
    skill_extractor = None
    job_matcher = None
    summarizer = None
    skill_gap_analyzer = None
    resume_improver = None
    linkedin_helper = None
    
    def get_parser():
        nonlocal parser
        if parser is None:
            parser = ResumeParser()
        return parser
    
    def get_skill_extractor():
        nonlocal skill_extractor
        if skill_extractor is None:
            skill_extractor = SkillExtractor()
        return skill_extractor
    
    def get_job_matcher():
        nonlocal job_matcher
        if job_matcher is None:
            job_matcher = JobMatcher()
        return job_matcher
    
    def get_summarizer():
        nonlocal summarizer
        if summarizer is None:
            summarizer = ResumeSummarizer()
        return summarizer
    
    def get_skill_gap_analyzer():
        nonlocal skill_gap_analyzer
        if skill_gap_analyzer is None:
            skill_gap_analyzer = SkillGapAnalyzer()
        return skill_gap_analyzer
    
    # NEW: Getter functions for resume improver and LinkedIn helper
    def get_resume_improver():
        nonlocal resume_improver
        if resume_improver is None:
            resume_improver = ResumeImprover()
        return resume_improver
    
    def get_linkedin_helper():
        nonlocal linkedin_helper
        if linkedin_helper is None:
            linkedin_helper = LinkedInHelper()
        return linkedin_helper
    
    @app.route('/')
    def index():
        return render_template('index.html')
    
    @app.route('/upload', methods=['GET', 'POST'])
    def upload_resume():
        if request.method == 'POST':
            # Check if file was uploaded
            if 'resume' not in request.files:
                flash('No file selected', 'error')
                return redirect(request.url)
            
            file = request.files['resume']
            
            if file.filename == '':
                flash('No file selected', 'error')
                return redirect(request.url)
            
            if not FileHandler.allowed_file(file.filename):
                flash('File type not allowed. Please upload PDF or TXT', 'error')
                return redirect(request.url)
            
            try:
                # Save uploaded file
                filepath, filename = FileHandler.save_uploaded_file(file)
                
                # Extract text from file
                text = FileHandler.extract_text(filepath)
                
                if not text or len(text.strip()) < 50:
                    flash('Could not extract enough text from the file', 'error')
                    return redirect(request.url)
                
                # Parse resume
                parser = get_parser()
                parsed_data = parser.parse(text)
                
                # Extract skills
                skill_extractor = get_skill_extractor()
                skills_data = skill_extractor.extract_all_skills(text)
                
                # Generate summary
                summarizer = get_summarizer()
                summary_data = summarizer.summarize(
                    text, 
                    resume_data={
                        'personal_info': parsed_data['personal_info'],
                        'skills': skills_data['skills']
                    }
                )
                
                # Combine all data
                result = {
                    'filename': filename,
                    'parsed': parsed_data,
                    'skills': skills_data,
                    'summary': summary_data,
                    'text_preview': text[:500] + '...' if len(text) > 500 else text
                }
                
                # Store in session for results page
                session['resume_result'] = result
                
                # Clean up uploaded file
                os.remove(filepath)
                
                return redirect(url_for('results'))
                
            except Exception as e:
                flash(f'Error processing file: {str(e)}', 'error')
                return redirect(request.url)
        
        return render_template('upload.html')
    
    @app.route('/results')
    def results():
        result = session.get('resume_result', None)
        if not result:
            flash('No resume data found. Please upload a resume first.', 'warning')
            return redirect(url_for('upload_resume'))
        return render_template('results.html', result=result)
    
    @app.route('/match-job', methods=['GET', 'POST'])
    def match_job():
        result = session.get('resume_result', None)
        if not result:
            flash('Please upload a resume first', 'warning')
            return redirect(url_for('upload_resume'))
        
        skills = result['skills']['skills']
        
        if request.method == 'POST':
            job_description = request.form.get('job_description', '')
            
            if job_description:
                # Match with custom job description
                matcher = get_job_matcher()
                match_result = matcher.match_with_custom_job(skills, job_description)
                
                return render_template('match_results.html', 
                                     match=match_result,
                                     skills=skills,
                                     job_description=job_description[:200] + '...')
            else:
                # Match with predefined roles
                matcher = get_job_matcher()
                matches = matcher.match_with_job_roles(skills)
                recommendations = matcher.get_recommendations(skills)
                
                return render_template('job_matches.html',
                                     matches=matches,
                                     recommendations=recommendations,
                                     skills=skills)
        
        return render_template('match_job.html', skills=skills)
    
    # ===== SKILL GAP ANALYSIS ROUTES =====
    
    @app.route('/skill-gap-analysis', methods=['GET', 'POST'])
    def skill_gap_analysis():
        """Skill gap analysis page"""
        result = session.get('resume_result', None)
        if not result:
            flash('Please upload a resume first', 'warning')
            return redirect(url_for('upload_resume'))
        
        skills = result['skills']['skills']
        analyzer = get_skill_gap_analyzer()
        job_roles = analyzer.get_all_job_roles()
        
        if request.method == 'POST':
            target_role = request.form.get('target_role')
            
            if target_role:
                # Perform gap analysis
                gap_result = analyzer.analyze_skill_gap(skills, target_role)
                
                # Find similar roles
                similar_roles = analyzer.find_similar_roles(skills)
                
                # Generate learning path for missing skills
                missing = gap_result['required_skills']['missing'] + gap_result['preferred_skills']['missing']
                learning_path = analyzer.generate_learning_path(missing[:5])
                
                return render_template('skill_gap_results.html',
                                     gap_result=gap_result,
                                     similar_roles=similar_roles,
                                     learning_path=learning_path,
                                     current_skills=skills,
                                     target_role=target_role)
        
        return render_template('skill_gap_analysis.html', 
                             skills=skills, 
                             job_roles=job_roles)
    
    @app.route('/career-path')
    def career_path():
        """Career path visualization"""
        result = session.get('resume_result', None)
        if not result:
            flash('Please upload a resume first', 'warning')
            return redirect(url_for('upload_resume'))
        
        skills = result['skills']['skills']
        analyzer = get_skill_gap_analyzer()
        
        # Find all matching roles
        similar_roles = analyzer.find_similar_roles(skills, top_n=10)
        
        # Calculate career progression
        career_levels = [
            {'level': 'Entry Level', 'years': '0-2', 'roles': []},
            {'level': 'Mid Level', 'years': '3-5', 'roles': []},
            {'level': 'Senior Level', 'years': '5-8', 'roles': []},
            {'level': 'Lead/Manager', 'years': '8+', 'roles': []}
        ]
        
        # Categorize roles by level (simplified)
        for role in similar_roles:
            if 'Junior' in role['role'] or 'Entry' in role['role']:
                career_levels[0]['roles'].append(role)
            elif 'Senior' in role['role'] or 'Lead' in role['role']:
                career_levels[2]['roles'].append(role)
            elif 'Manager' in role['role'] or 'Director' in role['role']:
                career_levels[3]['roles'].append(role)
            else:
                career_levels[1]['roles'].append(role)
        
        return render_template('career_path.html', career_levels=career_levels)
    
    # ===== NEW JOB SEEKER ENHANCEMENT ROUTES =====
    
    @app.route('/resume-improvement')
    def resume_improvement():
        """Resume improvement suggestions"""
        result = session.get('resume_result', None)
        if not result:
            flash('Please upload a resume first', 'warning')
            return redirect(url_for('upload_resume'))
        
        improver = get_resume_improver()
        analysis = improver.analyze_resume_strength(result['parsed'], result['skills'])
        improvement_plan = improver.generate_improvement_plan(analysis['scores'], analysis['suggestions'])
        
        # Get keyword analysis
        keyword_analysis = improver.get_keyword_analysis(
            result['parsed'].get('full_text', ''),
            result.get('target_role')
        )
        
        return render_template('resume_improvement.html',
                             analysis=analysis,
                             improvement_plan=improvement_plan,
                             keyword_analysis=keyword_analysis,
                             result=result)
    
    @app.route('/linkedin-optimization', methods=['GET', 'POST'])
    def linkedin_optimization():
        """LinkedIn profile optimization tips"""
        result = session.get('resume_result', None)
        if not result:
            flash('Please upload a resume first', 'warning')
            return redirect(url_for('upload_resume'))
        
        helper = get_linkedin_helper()
        skills = result['skills']['skills']
        
        if request.method == 'POST':
            target_role = request.form.get('target_role', '')
            
            # Generate LinkedIn content
            headline = helper.generate_headline(target_role or 'default', skills)
            summary_template = helper.generate_summary_template(result['parsed'], skills)
            
            return render_template('linkedin_results.html',
                                 headline=headline,
                                 summary_template=summary_template,
                                 target_role=target_role,
                                 skills=skills)
        
        return render_template('linkedin_optimization.html', skills=skills)
    
    @app.route('/job-search-tips')
    def job_search_tips():
        """Job search tips and resources"""
        helper = get_linkedin_helper()
        
        networking_tips = helper.get_networking_tips()
        job_search_tips = helper.get_job_search_tips()
        
        return render_template('job_search_tips.html',
                             networking_tips=networking_tips,
                             job_search_tips=job_search_tips)
    
    @app.route('/clear')
    def clear_session():
        session.clear()
        flash('Session cleared', 'info')
        return redirect(url_for('index'))