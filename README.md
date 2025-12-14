Career Compass 
A professional AI-powered career guidance and resume optimization tool built with Streamlit and Google's Gemini AI.

Overview
Career Compass helps job seekers optimize their resumes for Applicant Tracking Systems (ATS) and provides personalized career advice. The application analyzes resumes against job descriptions, identifies skill gaps, detects common resume mistakes, and offers AI-generated suggestions for improvement.​

Features
1. Job Match Analyzer
ATS Score Calculator: Compares resume skills against job description requirements

Skill Matching: Identifies matched and missing skills

Score Grading: Categorizes matches as Excellent (8+), Good (6-8), Fair (4-6), or Needs Work (<4)

Visual Feedback: Color-coded scores with detailed breakdowns

2. Resume Quality Checker
Grammar & Spelling: Detects common writing errors

ATS Optimization: Identifies personal pronouns, weak language, and missing metrics

Content Analysis: Checks for quantifiable achievements and action verbs

Length Validator: Ensures resume is neither too short nor too long (ideal: 200-800 words)

3. Career Mentor AI
AI-Powered Q&A: Get personalized career advice using Google Gemini

Suggested Questions: Pre-loaded career questions for quick guidance

Context-Aware Responses: Tailored advice based on your queries

4. PDF Resume Upload
Upload and parse PDF resumes automatically

Extract text for instant analysis

5. Theme Customization
Toggle between Light and Dark themes

Modern glassmorphism UI with gradient effects

Smooth animations and professional typography​

Tech Stack
Frontend: Streamlit

AI Engine: Google Generative AI (Gemini 1.5 Flash / Gemini Pro)

PDF Processing: PyPDF

Environment Management: python-dotenv

Language: Python 3.8+

Installation
Prerequisites
bash
python --version  # Ensure Python 3.8 or higher
Setup Steps
Clone or download the project

bash
cd career-compass-streamlit
Create virtual environment (recommended)

bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
Install dependencies

bash
pip install streamlit pypdf python-dotenv google-generativeai
Or if you have requirements.txt:

bash
pip install -r requirements.txt
Configure API Key

Create a .env file in the project root:

bash
GEMINI_API_KEY=your_api_key_here
Get your Gemini API key from: https://aistudio.google.com/app/apikey​

Run the application

bash
streamlit run app.py
The app will open automatically at http://localhost:8501

Project Structure
text
career-compass-streamlit/
├── app.py                  # Main Streamlit application
├── .env                    # Environment variables (API keys)
├── requirements.txt        # Python dependencies
├── README.md              # This file
└── venv/                  # Virtual environment (optional)
Usage Guide
Analyzing Resume Match
Navigate to Job Match Analyzer page

Paste or upload your resume

Paste the job description

Click Analyze Match

Review:

ATS Score (out of 10)

Matched skills

Missing skills

AI-generated improvement tips

Checking Resume Quality
Go to Resume Quality Checker (if separate page)

Upload or paste resume text

Click Check Resume

Review issues, warnings, and suggestions across:

Grammar corrections

ATS optimization tips

Content improvements

Getting Career Advice
Navigate to Career Q&A / Career Mentor page

Type your career question or select from suggested questions

Click Get Advice

Receive personalized AI-generated guidance​

Configuration
Customizing Skills List
Edit the SKILL_LIST in app.py to add more technical skills:

python
SKILL_LIST = [
    "python", "java", "react", "docker", "aws",
    # Add your skills here
]
Adjusting Scoring Thresholds
Modify score categories in compute_match_score():

python
if score >= 8:
    label = "Excellent Match"
elif score >= 6:
    label = "Good Match"
# Adjust thresholds as needed
Changing AI Model
Update the Gemini model in the code:

python
model = genai.GenerativeModel("gemini-1.5-flash")  # or "gemini-pro"
Troubleshooting
API Key Issues
Ensure .env file is in the project root directory​

API key format: GEMINI_API_KEY=AIzaSyC... (no quotes or spaces)

Use load_dotenv(override=True) if environment variables conflict

Verify key at: https://aistudio.google.com/app/apikey

Model Not Found Error
Change model name from gemini-1.5-flash to gemini-pro if needed​

Run: python -c "import google.generativeai as genai; print(genai.list_models())" to see available models

PDF Upload Issues
Ensure pypdf is installed: pip install pypdf

Some encrypted or scanned PDFs may not parse correctly

Try copy-pasting text directly as alternative

Future Enhancements
 Resume template suggestions

 Industry-specific skill recommendations

 Cover letter generator

 LinkedIn profile optimizer

 Interview preparation module

 Job search tracker integration

License
[Specify your license - MIT, Apache 2.0, etc.]




