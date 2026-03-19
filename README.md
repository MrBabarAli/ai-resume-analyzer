# 📄 AI Resume Analyzer

Complete AI-powered resume analysis system with skill extraction, job matching, and LinkedIn optimization

## 🚀 Overview

A comprehensive AI-powered web application that helps job seekers optimize their resumes, identify skill gaps, and find their dream jobs. The system uses state-of-the-art NLP models to analyze resumes and provide actionable insights.

## ✨ Features

### 🔍 Core Analysis
- 📄 **Resume Parsing** - Extract name, email, phone, education, and experience from PDF/TXT files
- 🤖 **Skill Extraction** - Identify technical and soft skills using BERT NER model
- 📊 **Job Matching** - Match your skills with 8+ predefined job roles using semantic search
- ✍️ **AI Summarization** - Generate professional summaries using BART transformer

### 💼 Job Seeker Tools
- 📈 **Skill Gap Analysis** - Compare your skills with target job requirements
- 🎯 **Career Path Visualization** - See potential career progression with timeline estimates
- ⭐ **Resume Strength Scoring** - Get a 0-100% score across 5 key categories
- 📝 **Personalized Suggestions** - Receive actionable improvement tips
- 🔗 **LinkedIn Optimization** - Generate professional headlines and summary templates
- 💡 **Job Search Tips** - Practical advice for networking and interviewing
- 📚 **Learning Path** - Personalized course recommendations for missing skills

## 🛠️ Tech Stack

### Backend
- **Python 3.12+** - Core programming language
- **Flask 2.3.3** - Web framework
- **Jinja2** - Template engine

### AI/ML Models
- **BERT NER** (`dslim/bert-base-NER`) - Skill extraction (1.3GB)
- **BART** (`facebook/bart-large-cnn`) - Resume summarization (1.6GB)
- **Sentence Transformers** (`all-MiniLM-L6-v2`) - Semantic job matching (80MB)
- **spaCy** (`en_core_web_sm`) - Text processing

### Frontend
- **HTML5/CSS3** - Structure and styling
- **Bootstrap 5** - Responsive UI components
- **Font Awesome** - Icons and visuals
- **JavaScript** - Interactive features

### PDF Processing
- **PyPDF2** - PDF text extraction
- **pdfplumber** - Advanced PDF parsing

## 📋 Prerequisites

- Python 3.12 or higher
- 8GB+ RAM (16GB recommended)
- 5GB+ free disk space for models
- Internet connection (first run only)

## 🔧 Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/MrBabarAli/ai-resume-analyzer.git
cd ai-resume-analyzer
## Create Virtual Environment
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
## Step 3: Install Dependencies
pip install -r requirements.txt
python -m spacy download en_core_web_sm
##  Run the Application
python run.py