import os
import streamlit as st
from pypdf import PdfReader
from dotenv import load_dotenv
import google.generativeai as genai
import re
from collections import Counter


# --- Configuration & Initialization ---
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Initialize Session State
if 'theme' not in st.session_state:
    st.session_state.theme = 'light'
if 'analysis_done' not in st.session_state:
    st.session_state.analysis_done = False
if 'resume_analysis' not in st.session_state:
    st.session_state.resume_analysis = None

st.set_page_config(
    page_title="Career Compass | ATS Optimizer", 
    page_icon="🧭", 
    layout="wide",
    initial_sidebar_state="expanded"
)


# --- GLOBAL CONSTANTS ---
SKILL_LIST = [
    "python", "java", "c", "c++", "c#", "javascript", "typescript", "go", "rust", "scala",
    "sql", "mysql", "postgresql", "mongodb", "redis", "cassandra", "elasticsearch",
    "html", "css", "sass", "bootstrap", "tailwind",
    "react", "angular", "vue", "svelte", "next.js", "node", "express", "django", "flask", "fastapi", "spring boot",
    "aws", "azure", "gcp", "docker", "kubernetes", "terraform", "ansible", "jenkins",
    "machine learning", "deep learning", "nlp", "computer vision", "data science",
    "pandas", "numpy", "scikit-learn", "pytorch", "tensorflow", "keras",
    "git", "github", "gitlab", "bitbucket", "ci/cd", "agile", "scrum", "jira",
    "linux", "bash", "shell scripting", "rest api", "graphql", "microservices",
    "data structures", "algorithms", "system design", "oop", "design patterns",
    "communication", "leadership", "problem solving", "teamwork", "project management"
]

# ATS-friendly keywords and phrases
ATS_KEYWORDS = {
    "action_verbs": [
        "achieved", "improved", "trained", "managed", "created", "resolved", "volunteered",
        "influenced", "increased", "decreased", "ideas", "negotiated", "launched", "revenue",
        "under budget", "won", "retention", "successfully", "exceeded", "implemented",
        "developed", "led", "designed", "optimized", "automated", "streamlined"
    ],
    "quantifiable_words": [
        "million", "thousand", "percentage", "%", "$", "revenue", "profit", "customers",
        "users", "projects", "team", "budget", "growth", "reduction", "increase"
    ],
    "red_flags": [
        "responsible for", "duties included", "references available upon request",
        "i", "me", "my", "we", "our"
    ]
}

ROLES_KB = [
    {
        "name": "data scientist",
        "aliases": ["data science", "ml engineer", "ai engineer", "machine learning"],
        "skills": ["Python", "Pandas", "NumPy", "Scikit-learn", "SQL", "Statistics", "Machine Learning", "Deep Learning", "PyTorch", "TensorFlow"],
        "roadmap": "Master Python & SQL → Learn Data Analysis (Pandas, NumPy) → Study Statistics & Probability → Learn ML Algorithms → Deep Learning Frameworks → Build End-to-End Projects → Deploy Models"
    },
    {
        "name": "data analyst",
        "aliases": ["business analyst", "bi analyst", "business intelligence"],
        "skills": ["SQL", "Excel", "Power BI", "Tableau", "Python", "Data Visualization", "Statistics", "ETL"],
        "roadmap": "Advanced Excel → SQL Mastery → Visualization Tools (Power BI/Tableau) → Basic Python → Statistical Analysis → Domain Knowledge → Dashboard Building"
    },
    {
        "name": "frontend developer",
        "aliases": ["front-end", "web developer", "ui developer", "react developer"],
        "skills": ["HTML", "CSS", "JavaScript", "React", "TypeScript", "Redux", "Tailwind CSS", "Git", "REST APIs", "Responsive Design"],
        "roadmap": "HTML/CSS Mastery → JavaScript Deep Dive → Modern Frontend Framework (React/Vue) → State Management → API Integration → Testing → Performance Optimization"
    },
    {
        "name": "backend developer",
        "aliases": ["back-end", "server-side", "api developer"],
        "skills": ["Python", "Java", "Node.js", "SQL", "NoSQL", "REST APIs", "Docker", "Authentication", "System Design"],
        "roadmap": "Choose Language (Python/Java/Node) → Database Design → Build REST APIs → Authentication & Security → Caching & Performance → Basic DevOps → Microservices"
    },
    {
        "name": "full stack developer",
        "aliases": ["fullstack", "full-stack", "mern", "mean"],
        "skills": ["JavaScript", "React", "Node.js", "SQL", "MongoDB", "Git", "Docker", "AWS", "System Design"],
        "roadmap": "Frontend Proficiency → Backend Development → Database Management → API Design → Authentication → Deployment → CI/CD → System Design"
    }
]


# --- FIXED LIGHT THEME CSS ---
LIGHT_THEME_CSS = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    * { font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }
    .stApp { background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%); color: #0f172a; }
    .block-container { padding: 3rem 2rem 4rem; max-width: 1400px; }

    h1 { color: #0f172a !important; font-weight: 800 !important; font-size: 2.5rem !important; letter-spacing: -0.02em; margin-bottom: 0.5rem !important; }
    h2 { color: #1e293b !important; font-weight: 700 !important; font-size: 1.875rem !important; margin-bottom: 1rem !important; }
    h3 { color: #334155 !important; font-weight: 600 !important; font-size: 1.5rem !important; }
    h4 { color: #475569 !important; font-weight: 600 !important; font-size: 1.25rem !important; }
    p, label, .stMarkdown { color: #334155 !important; line-height: 1.7; }

    .modern-card {
        background: #ffffff; border-radius: 16px; padding: 2rem; margin-bottom: 1.5rem;
        border: 1px solid #e2e8f0; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .modern-card:hover { box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.08), 0 10px 10px -5px rgba(0, 0, 0, 0.04); transform: translateY(-2px); }

    .hero-card { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white !important; border: none; box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3); }
    .hero-card h1, .hero-card h2, .hero-card p { color: white !important; }

    .score-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border: none; padding: 2rem;
        text-align: center; border-radius: 16px; box-shadow: 0 10px 40px rgba(102, 126, 234, 0.25);
        position: relative; overflow: hidden;
    }
    .score-card::before {
        content: ''; position: absolute; top: -50%; left: -50%; width: 200%; height: 200%;
        background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
        animation: pulse 3s ease-in-out infinite;
    }
    @keyframes pulse { 0%, 100% { opacity: 0.5; } 50% { opacity: 0.8; } }

    .stTextArea textarea, .stTextInput input {
        background: #ffffff !important; border: 2px solid #e2e8f0 !important; border-radius: 12px !important;
        color: #1e293b !important; font-size: 0.95rem !important; transition: all 0.2s ease !important; padding: 0.75rem !important;
    }
    .stTextArea textarea:focus, .stTextInput input:focus {
        border-color: #667eea !important; box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1) !important; outline: none !important;
    }

    div[data-testid="stFileUploader"] {
        background: #f8fafc; border: 2px dashed #cbd5e1; border-radius: 12px; padding: 2rem; transition: all 0.3s ease;
    }
    div[data-testid="stFileUploader"]:hover { border-color: #667eea; background: #eff6ff; }

    .pill {
        display: inline-block; margin: 6px 4px; padding: 8px 16px; border-radius: 24px;
        font-size: 0.875rem; font-weight: 600; background: #f1f5f9; color: #475569;
        border: 1px solid #e2e8f0; transition: all 0.2s ease;
    }
    .pill:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1); }
    .pill-matched { background: linear-gradient(135deg, #10b981 0%, #059669 100%) !important; color: white !important; border: none !important; box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3) !important; }
    .pill-missing { background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%) !important; color: white !important; border: none !important; box-shadow: 0 4px 12px rgba(245, 158, 11, 0.3) !important; }
    .pill-error { background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%) !important; color: white !important; border: none !important; box-shadow: 0 4px 12px rgba(239, 68, 68, 0.3) !important; }
    .pill-success { background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%) !important; color: white !important; border: none !important; box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3) !important; }

    .metric-value { font-size: 4rem; font-weight: 900; color: white; line-height: 1; margin-bottom: 0.5rem; text-shadow: 0 2px 10px rgba(0, 0, 0, 0.2); position: relative; z-index: 1; }
    .metric-label { font-size: 1.125rem; font-weight: 600; color: rgba(255, 255, 255, 0.95); text-transform: uppercase; letter-spacing: 0.05em; position: relative; z-index: 1; }

    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; border-radius: 12px; border: none;
        padding: 0.875rem 2rem; font-weight: 600; font-size: 1rem; transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3); text-transform: none; letter-spacing: 0.01em;
    }
    .stButton>button:hover { transform: translateY(-2px); box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4); background: linear-gradient(135deg, #5568d3 0%, #6a3f8f 100%); }
    .stButton>button:active { transform: translateY(0); }

    .stProgress > div > div { background: linear-gradient(90deg, #10b981 0%, #059669 100%); border-radius: 8px; height: 12px; }

    section[data-testid="stSidebar"] { background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%); border-right: 1px solid #e2e8f0; box-shadow: 4px 0 12px rgba(0, 0, 0, 0.03); }
    .sidebar-title {
        color: #667eea !important; font-weight: 900 !important; font-size: 1.5rem !important; letter-spacing: 0.05em; padding: 1rem 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
    }

    .stTabs [data-baseweb="tab-list"] { gap: 8px; background: #f8fafc; border-radius: 12px; padding: 4px; }
    .stTabs [data-baseweb="tab"] { border-radius: 8px; padding: 12px 24px; font-weight: 600; transition: all 0.2s ease; }
    .stTabs [aria-selected="true"] { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }

    @keyframes slideIn { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
    .modern-card { animation: slideIn 0.4s ease-out; }

    .helper-text { font-size: 0.875rem; color: #64748b; font-style: italic; margin-top: 0.5rem; }
    .stSpinner > div { border-top-color: #667eea !important; }

    /* FIXED: Better contrast for issue cards in light mode */
    .issue-card {
        background: #fef2f2; border-left: 4px solid #dc2626; padding: 1rem; border-radius: 8px; margin: 0.5rem 0;
    }
    .issue-card p { color: #991b1b !important; }

    .fix-card {
        background: #f0fdf4; border-left: 4px solid #16a34a; padding: 1rem; border-radius: 8px; margin: 0.5rem 0;
    }
    .fix-card p { color: #166534 !important; }

    .warning-card {
        background: #fffbeb; border-left: 4px solid #d97706; padding: 1rem; border-radius: 8px; margin: 0.5rem 0;
    }
    .warning-card p { color: #92400e !important; }

    /* FIXED: AI Insight box with better contrast */
    .insight-box {
        background: #eff6ff; 
        padding: 1.25rem; 
        border-radius: 12px; 
        border-left: 4px solid #2563eb;
        margin: 1rem 0;
    }
    .insight-box h4 { color: #1e40af !important; margin: 0 0 0.5rem 0; }
    .insight-box p { color: #1e3a8a !important; margin: 0; font-weight: 500; }

    /* FIXED: Action items box */
    .action-box {
        background: #fef3c7;
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #f59e0b;
    }
    .action-box h4 { color: #92400e !important; margin-bottom: 0.75rem; }
    .action-box ol { color: #78350f !important; margin: 0; padding-left: 1.5rem; line-height: 1.8; }
    .action-box ol li { margin: 0.5rem 0; }

    /* FIXED: Career advice box */
    .advice-box {
        background: #f0f9ff;
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #0284c7;
    }
    .advice-box h3, .advice-box h4 { color: #0c4a6e !important; margin-bottom: 1rem; }
    .advice-box p, .advice-box ul, .advice-box ol { color: #075985 !important; }

    @media (max-width: 768px) {
        .block-container { padding: 2rem 1rem; }
        h1 { font-size: 2rem !important; }
        .metric-value { font-size: 3rem; }
        .modern-card { padding: 1.5rem; }
    }
    </style>
"""

# --- FIXED DARK THEME CSS ---
DARK_THEME_CSS = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    * { font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }
    .stApp { background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); color: #f8fafc; }
    .block-container { padding: 3rem 2rem 4rem; max-width: 1400px; }

    h1 { color: #f1f5f9 !important; font-weight: 800 !important; font-size: 2.5rem !important; letter-spacing: -0.02em; margin-bottom: 0.5rem !important; }
    h2 { color: #e2e8f0 !important; font-weight: 700 !important; font-size: 1.875rem !important; margin-bottom: 1rem !important; }
    h3 { color: #cbd5e1 !important; font-weight: 600 !important; font-size: 1.5rem !important; }
    h4 { color: #94a3b8 !important; font-weight: 600 !important; font-size: 1.25rem !important; }
    p, label, .stMarkdown { color: #cbd5e1 !important; line-height: 1.7; }

    .modern-card {
        background: rgba(30, 41, 59, 0.8); backdrop-filter: blur(10px); border-radius: 16px; padding: 2rem; margin-bottom: 1.5rem;
        border: 1px solid rgba(148, 163, 184, 0.1); box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3); transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .modern-card:hover { box-shadow: 0 20px 60px rgba(0, 0, 0, 0.5); transform: translateY(-2px); border-color: rgba(102, 126, 234, 0.3); }

    .hero-card { background: linear-gradient(135deg, #4c1d95 0%, #5b21b6 100%); color: white !important; border: 1px solid rgba(139, 92, 246, 0.3); box-shadow: 0 10px 40px rgba(76, 29, 149, 0.4); }
    .hero-card h1, .hero-card h2, .hero-card p { color: white !important; }

    .score-card {
        background: linear-gradient(135deg, #4c1d95 0%, #5b21b6 100%); border: 1px solid rgba(139, 92, 246, 0.3); padding: 2rem;
        text-align: center; border-radius: 16px; box-shadow: 0 10px 40px rgba(76, 29, 149, 0.4); position: relative; overflow: hidden;
    }
    .score-card::before {
        content: ''; position: absolute; top: -50%; left: -50%; width: 200%; height: 200%;
        background: radial-gradient(circle, rgba(139, 92, 246, 0.2) 0%, transparent 70%); animation: pulse 3s ease-in-out infinite;
    }
    @keyframes pulse { 0%, 100% { opacity: 0.5; } 50% { opacity: 0.8; } }

    .stTextArea textarea, .stTextInput input {
        background: rgba(15, 23, 42, 0.6) !important; border: 2px solid rgba(51, 65, 85, 0.8) !important; border-radius: 12px !important;
        color: #f1f5f9 !important; font-size: 0.95rem !important; transition: all 0.2s ease !important; padding: 0.75rem !important;
    }
    .stTextArea textarea:focus, .stTextInput input:focus {
        border-color: #8b5cf6 !important; box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.2) !important; outline: none !important; background: rgba(15, 23, 42, 0.8) !important;
    }

    div[data-testid="stFileUploader"] {
        background: rgba(30, 41, 59, 0.4); border: 2px dashed rgba(100, 116, 139, 0.5); border-radius: 12px; padding: 2rem; transition: all 0.3s ease;
    }
    div[data-testid="stFileUploader"]:hover { border-color: #8b5cf6; background: rgba(76, 29, 149, 0.2); }

    .pill {
        display: inline-block; margin: 6px 4px; padding: 8px 16px; border-radius: 24px;
        font-size: 0.875rem; font-weight: 600; background: rgba(51, 65, 85, 0.6); color: #cbd5e1;
        border: 1px solid rgba(71, 85, 105, 0.5); transition: all 0.2s ease;
    }
    .pill:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3); }
    .pill-matched { background: linear-gradient(135deg, #059669 0%, #047857 100%) !important; color: white !important; border: none !important; box-shadow: 0 4px 12px rgba(5, 150, 105, 0.4) !important; }
    .pill-missing { background: linear-gradient(135deg, #d97706 0%, #b45309 100%) !important; color: white !important; border: none !important; box-shadow: 0 4px 12px rgba(217, 119, 6, 0.4) !important; }
    .pill-error { background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%) !important; color: white !important; border: none !important; box-shadow: 0 4px 12px rgba(220, 38, 38, 0.4) !important; }
    .pill-success { background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important; color: white !important; border: none !important; box-shadow: 0 4px 12px rgba(37, 99, 235, 0.4) !important; }

    .metric-value { font-size: 4rem; font-weight: 900; color: white; line-height: 1; margin-bottom: 0.5rem; text-shadow: 0 2px 20px rgba(139, 92, 246, 0.5); position: relative; z-index: 1; }
    .metric-label { font-size: 1.125rem; font-weight: 600; color: rgba(255, 255, 255, 0.95); text-transform: uppercase; letter-spacing: 0.05em; position: relative; z-index: 1; }

    .stButton>button {
        background: linear-gradient(135deg, #7c3aed 0%, #5b21b6 100%); color: white; border-radius: 12px; border: none;
        padding: 0.875rem 2rem; font-weight: 600; font-size: 1rem; transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 4px 12px rgba(124, 58, 237, 0.4); text-transform: none; letter-spacing: 0.01em;
    }
    .stButton>button:hover { transform: translateY(-2px); box-shadow: 0 8px 20px rgba(124, 58, 237, 0.6); background: linear-gradient(135deg, #6d28d9 0%, #4c1d95 100%); }
    .stButton>button:active { transform: translateY(0); }

    .stProgress > div > div { background: linear-gradient(90deg, #10b981 0%, #059669 100%); border-radius: 8px; height: 12px; }

    section[data-testid="stSidebar"] { background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%); border-right: 1px solid rgba(51, 65, 85, 0.5); box-shadow: 4px 0 12px rgba(0, 0, 0, 0.3); }
    .sidebar-title {
        color: #a78bfa !important; font-weight: 900 !important; font-size: 1.5rem !important; letter-spacing: 0.05em; padding: 1rem 0;
        background: linear-gradient(135deg, #a78bfa 0%, #c084fc 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
    }

    .stTabs [data-baseweb="tab-list"] { gap: 8px; background: rgba(30, 41, 59, 0.6); border-radius: 12px; padding: 4px; }
    .stTabs [data-baseweb="tab"] { border-radius: 8px; padding: 12px 24px; font-weight: 600; transition: all 0.2s ease; color: #cbd5e1; }
    .stTabs [aria-selected="true"] { background: linear-gradient(135deg, #7c3aed 0%, #5b21b6 100%); color: white; }

    @keyframes slideIn { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
    .modern-card { animation: slideIn 0.4s ease-out; }

    .helper-text { font-size: 0.875rem; color: #94a3b8; font-style: italic; margin-top: 0.5rem; }
    .stSpinner > div { border-top-color: #8b5cf6 !important; }

    /* FIXED: Better visibility for issue cards in dark mode */
    .issue-card {
        background: rgba(127, 29, 29, 0.4); border-left: 4px solid #ef4444; padding: 1rem; border-radius: 8px; margin: 0.5rem 0;
    }
    .issue-card p { color: #fca5a5 !important; font-weight: 500; }

    .fix-card {
        background: rgba(20, 83, 45, 0.4); border-left: 4px solid #22c55e; padding: 1rem; border-radius: 8px; margin: 0.5rem 0;
    }
    .fix-card p { color: #86efac !important; font-weight: 500; }

    .warning-card {
        background: rgba(113, 63, 18, 0.4); border-left: 4px solid #f59e0b; padding: 1rem; border-radius: 8px; margin: 0.5rem 0;
    }
    .warning-card p { color: #fcd34d !important; font-weight: 500; }

    /* FIXED: AI Insight box with better visibility in dark mode */
    .insight-box {
        background: rgba(30, 58, 138, 0.3); 
        padding: 1.25rem; 
        border-radius: 12px; 
        border-left: 4px solid #3b82f6;
        margin: 1rem 0;
    }
    .insight-box h4 { color: #93c5fd !important; margin: 0 0 0.5rem 0; }
    .insight-box p { color: #dbeafe !important; margin: 0; font-weight: 500; }

    /* FIXED: Action items box in dark mode */
    .action-box {
        background: rgba(113, 63, 18, 0.3);
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #f59e0b;
    }
    .action-box h4 { color: #fcd34d !important; margin-bottom: 0.75rem; }
    .action-box ol { color: #fde68a !important; margin: 0; padding-left: 1.5rem; line-height: 1.8; }
    .action-box ol li { margin: 0.5rem 0; }

    /* FIXED: Career advice box in dark mode */
    .advice-box {
        background: rgba(30, 58, 138, 0.3);
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #0ea5e9;
    }
    .advice-box h3, .advice-box h4 { color: #7dd3fc !important; margin-bottom: 1rem; }
    .advice-box p, .advice-box ul, .advice-box ol { color: #bae6fd !important; }

    @media (max-width: 768px) {
        .block-container { padding: 2rem 1rem; }
        h1 { font-size: 2rem !important; }
        .metric-value { font-size: 3rem; }
        .modern-card { padding: 1.5rem; }
    }
    </style>
"""


# --- Inject CSS based on Theme State ---
if st.session_state.theme == 'dark':
    st.markdown(DARK_THEME_CSS, unsafe_allow_html=True)
else:
    st.markdown(LIGHT_THEME_CSS, unsafe_allow_html=True)


# --- HELPER FUNCTIONS ---
def toggle_theme():
    """Switches the theme between light and dark."""
    st.session_state.theme = 'dark' if st.session_state.theme == 'light' else 'light'


def extract_text_from_pdf(uploaded_file):
    try:
        reader = PdfReader(uploaded_file)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text
    except Exception:
        return ""


def extract_skills(text: str):
    if not text: return []
    text = text.lower()
    found = [skill for skill in SKILL_LIST if skill in text]
    return list(set(found))


def compute_match_score(jd_skills, resume_skills):
    if not jd_skills:
        return 0.0, "No Skills Found", "#94a3b8"
    matched = set(jd_skills) & set(resume_skills)
    score = (len(matched) / len(jd_skills)) * 10

    if score >= 8: 
        label, color = "Excellent Match", "#10b981"
    elif score >= 6: 
        label, color = "Good Match", "#3b82f6"
    elif score >= 4: 
        label, color = "Fair Match", "#f59e0b"
    else: 
        label, color = "Needs Work", "#ef4444"

    return round(score, 1), label, color


def get_missing_skills(jd_skills, resume_skills):
    return list(set(jd_skills) - set(resume_skills))


# --- RESUME ANALYSIS FUNCTIONS ---
def analyze_resume_issues(resume_text):
    """Analyze resume for common mistakes and ATS issues"""
    issues = []
    warnings = []
    suggestions = []

    if not resume_text or len(resume_text.strip()) < 100:
        return {"issues": ["Resume text too short"], "warnings": [], "suggestions": []}

    text_lower = resume_text.lower()

    # Check for personal pronouns (red flag)
    pronoun_count = sum(1 for word in re.findall(r'\b(i|me|my|we|our)\b', text_lower))
    if pronoun_count > 5:
        issues.append(f"Found {pronoun_count} personal pronouns (I, me, my). Use action verbs instead.")

    # Check for action verbs
    action_verb_count = sum(1 for verb in ATS_KEYWORDS["action_verbs"] if verb in text_lower)
    if action_verb_count < 5:
        warnings.append(f"Only {action_verb_count} strong action verbs found. Add more impactful verbs.")
    else:
        suggestions.append(f"Great! Found {action_verb_count} strong action verbs.")

    # Check for quantifiable achievements
    has_numbers = bool(re.search(r'\d+[%$]?|\b(increased|decreased|improved|reduced)\b.*\d+', text_lower))
    if not has_numbers:
        issues.append("No quantifiable achievements found. Add metrics and numbers.")

    # Check for red flag phrases
    red_flags_found = [phrase for phrase in ATS_KEYWORDS["red_flags"] if phrase in text_lower]
    if red_flags_found:
        issues.append(f"Found ATS red flags: {', '.join(red_flags_found[:3])}")

    # Check resume length
    word_count = len(resume_text.split())
    if word_count < 200:
        warnings.append(f"Resume is too short ({word_count} words). Aim for 400-600 words.")
    elif word_count > 800:
        warnings.append(f"Resume is too long ({word_count} words). Keep it concise (400-600 words).")
    else:
        suggestions.append(f"Good length! ({word_count} words)")

    # Check for contact information
    has_email = bool(re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', resume_text))
    has_phone = bool(re.search(r'\+?\d[\d\s()-]{8,}', resume_text))

    if not has_email:
        issues.append("No email address detected. Add contact information.")
    if not has_phone:
        warnings.append("No phone number detected. Consider adding it.")

    # Check for skills section
    skills_found = len(extract_skills(resume_text))
    if skills_found < 5:
        warnings.append(f"Only {skills_found} technical skills detected. Add more relevant skills.")
    else:
        suggestions.append(f"Good! Found {skills_found} technical skills.")

    # Check for common formatting issues
    if "references available upon request" in text_lower:
        issues.append("Remove 'References available upon request' - it's outdated.")

    if "objective" in text_lower and "summary" not in text_lower:
        warnings.append("Consider replacing 'Objective' with a 'Professional Summary'.")

    return {
        "issues": issues,
        "warnings": warnings,
        "suggestions": suggestions
    }


def get_ai_resume_corrections(resume_text, issues_found):
    """Use Gemini AI to suggest specific corrections"""
    if not GEMINI_API_KEY:
        return {
            "grammar_fixes": ["Enable Gemini API for grammar checking"],
            "ats_improvements": [
                "Use strong action verbs (Achieved, Implemented, Led)",
                "Add quantifiable metrics (Increased revenue by 25%)",
                "Include relevant keywords from job descriptions",
                "Remove personal pronouns and passive voice"
            ],
            "content_suggestions": [
                "Add a professional summary at the top",
                "Quantify achievements with numbers",
                "Highlight relevant technical skills",
                "Use bullet points for clarity"
            ]
        }

    prompt = f"""
    You are an expert resume writer and ATS optimization specialist.

    Analyze this resume and provide specific, actionable improvements:

    Resume Text:
    {resume_text[:2000]}

    Issues Found:
    {', '.join(issues_found[:5])}

    Provide exactly 3 sections:
    1. GRAMMAR_FIXES: 3-4 specific grammar/spelling corrections (if any)
    2. ATS_IMPROVEMENTS: 4-5 specific ways to improve ATS compatibility
    3. CONTENT_SUGGESTIONS: 4-5 ways to improve content and impact

    Format each suggestion as a short, actionable bullet point. Be specific and direct.
    """

    try:
        model = genai.GenerativeModel("models/gemini-1.5-flash")
        response = model.generate_content(prompt)
        text = response.text.strip()

        # Parse response
        grammar_fixes = []
        ats_improvements = []
        content_suggestions = []

        current_section = None
        for line in text.split('\n'):
            line = line.strip()
            if not line:
                continue

            if 'GRAMMAR' in line.upper():
                current_section = 'grammar'
            elif 'ATS' in line.upper():
                current_section = 'ats'
            elif 'CONTENT' in line.upper():
                current_section = 'content'
            elif line.startswith(('-', '*', '•', '1.', '2.', '3.', '4.', '5.')):
                cleaned = re.sub(r'^[-*•\d.]+\s*', '', line)
                if current_section == 'grammar':
                    grammar_fixes.append(cleaned)
                elif current_section == 'ats':
                    ats_improvements.append(cleaned)
                elif current_section == 'content':
                    content_suggestions.append(cleaned)

        return {
            "grammar_fixes": grammar_fixes[:4] if grammar_fixes else ["No major grammar issues detected"],
            "ats_improvements": ats_improvements[:5] if ats_improvements else ["Add more keywords", "Use action verbs"],
            "content_suggestions": content_suggestions[:5] if content_suggestions else ["Quantify achievements", "Add metrics"]
        }
    except Exception as e:
        return {
            "grammar_fixes": ["Error analyzing grammar - check API key"],
            "ats_improvements": ["Use strong action verbs", "Add quantifiable metrics", "Include relevant keywords"],
            "content_suggestions": ["Add professional summary", "Quantify achievements", "Highlight key skills"]
        }


def generate_ats_optimization_tips(jd_text, resume_text, score):
    """Generate specific tips to improve ATS score"""
    if not GEMINI_API_KEY:
        base_tips = [
            "**Match Keywords**: Add exact keywords from the job description",
            "**Use Action Verbs**: Start bullet points with strong verbs (Achieved, Led, Implemented)",
            "**Quantify Results**: Add numbers and metrics (Increased revenue by 30%)",
            "**Standard Format**: Use standard section headers (Experience, Education, Skills)",
            "**Avoid Graphics**: ATS can't read images, tables, or complex formatting"
        ]
        return base_tips

    prompt = f"""
    You are an ATS (Applicant Tracking System) optimization expert.

    Current ATS Score: {score}/10

    Job Description Keywords:
    {jd_text[:1000]}

    Resume Content:
    {resume_text[:1000]}

    Provide 5 SPECIFIC, actionable tips to increase the ATS score. Each tip should:
    - Be concrete and implementable immediately
    - Include examples where relevant
    - Focus on ATS compatibility

    Format each as a short bullet point starting with a bold keyword.
    """

    try:
        model = genai.GenerativeModel("models/gemini-1.5-flash")
        response = model.generate_content(prompt)
        tips = []
        for line in response.text.strip().split('\n'):
            line = line.strip()
            if line and (line.startswith(('-', '*', '•')) or re.match(r'^\d+\.', line)):
                cleaned = re.sub(r'^[-*•\d.]+\s*', '', line)
                if cleaned:
                    tips.append(cleaned)

        return tips[:5] if tips else ["Add relevant keywords", "Use standard formatting", "Quantify achievements"]
    except:
        return ["Match job keywords exactly", "Use action verbs", "Add quantifiable metrics", "Standard section headers", "Avoid complex formatting"]


def generate_actionable_tip(jd_text, resume_text, matched_skills, missing_skills, score, label):
    if not GEMINI_API_KEY:
        if missing_skills:
            top_missing = ', '.join(missing_skills[:3]).title()
            return f"**🎯 Quick Win:** Add experience with **{top_missing}** to your resume. These skills are directly mentioned in the JD."
        return "**✨ Pro Tip:** Quantify your achievements with metrics and numbers to stand out."

    prompt = f"""
    You are a senior career coach specializing in ATS optimization and resume writing.

    Job Description: {jd_text[:1200]}
    Resume: {resume_text[:1200]}
    Match Score: {score}/10 ({label})
    Missing Skills: {missing_skills[:5]}

    Provide ONE specific, actionable tip (max 2 sentences) to improve this application. 
    Focus on the highest-impact change. Be direct and use bold formatting for key terms.
    """

    try:
        model = genai.GenerativeModel("models/gemini-1.5-flash")
        response = model.generate_content(prompt)
        return response.text.strip()
    except:
        return "**💡 Focus Area:** Align your resume keywords with the job description to improve ATS compatibility."


def generate_career_answer(question: str):
    q_lower = question.lower()
    role_info = next((r for r in ROLES_KB if r["name"] in q_lower or any(a in q_lower for a in r["aliases"])), None)

    context = ""
    if role_info:
        context = f"Role: {role_info['name']}. Core Skills: {role_info['skills']}. Learning Path: {role_info['roadmap']}."

    if not GEMINI_API_KEY:
        if role_info:
            return f"""
            **Roadmap for {role_info['name'].title()}:**

            {role_info['roadmap']}

            **Essential Skills:** {', '.join(role_info['skills'])}

            **Next Steps:** Start with the fundamentals, build projects, and contribute to open source.
            """
        return "Focus on building strong fundamentals, work on real projects, and network within your target industry."

    prompt = f"""
    You are a senior career mentor with 15+ years of experience in tech recruitment and career development.

    User Question: "{question}"
    Relevant Context: {context}

    Provide a comprehensive, actionable answer (max 200 words). Structure your response with:
    1. Direct answer to the question
    2. Specific steps or roadmap
    3. Pro tips or insider advice

    Use markdown formatting (bold for emphasis). Be practical and encouraging.
    """

    try:
        model = genai.GenerativeModel("models/gemini-1.5-flash")
        response = model.generate_content(prompt)
        return response.text.strip()
    except:
        return "Unable to generate personalized advice right now. Please try again or check your API configuration."


def render_skill_pills(title, skills, pill_class=""):
    if not skills:
        st.markdown(f"<p class='helper-text' style='text-align: center; padding: 2rem 0;'>_No skills detected_</p>", unsafe_allow_html=True)
        return

    st.markdown(f"<h4 style='margin-bottom: 1rem;'>{title}</h4>", unsafe_allow_html=True)
    pills_html = "".join([f"<span class='pill {pill_class}'>{s.upper()}</span>" for s in sorted(skills)])
    st.markdown(f"<div style='line-height: 2.5;'>{pills_html}</div>", unsafe_allow_html=True)


# --- PAGES ---
def page_job_match():
    st.markdown(
        """
        <div class="modern-card hero-card">
            <h1 style="color: white !important; margin-bottom: 0.75rem !important;">🚀 ATS Score Analyzer</h1>
            <p style="color: rgba(255,255,255,0.95) !important; font-size: 1.1rem; margin: 0;">
                Get instant feedback on your resume's compatibility with job descriptions. 
                Powered by AI to help you land more interviews.
            </p>
        </div>
        """, unsafe_allow_html=True
    )

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown("### 📋 Job Description")
        jd_text = st.text_area(
            "Paste the full job description here",
            height=300,
            placeholder="Copy the entire job description from the job posting...\n\nInclude responsibilities, requirements, and preferred qualifications.",
            key="jd_input",
            label_visibility="collapsed"
        )
        st.caption(f"📊 Characters: {len(jd_text)}")

    with col2:
        st.markdown("### 📄 Your Resume")
        tab_paste, tab_upload = st.tabs(["📝 Paste Text", "📎 Upload PDF"])

        with tab_paste:
            resume_text = st.text_area(
                "Paste your resume content",
                height=250,
                placeholder="Paste your complete resume text here...\n\nInclude all sections: experience, skills, education, projects, etc.",
                key="resume_input",
                label_visibility="collapsed"
            )
            uploaded_file = None

        with tab_upload:
            uploaded_file = st.file_uploader(
                "Drop your resume PDF here",
                type=["pdf"],
                help="Upload a PDF version of your resume for automatic text extraction",
                label_visibility="collapsed"
            )
            if uploaded_file:
                st.success(f"✅ {uploaded_file.name} uploaded successfully!")

    st.markdown("<br>", unsafe_allow_html=True)

    col_btn1, col_btn2, col_btn3 = st.columns([2, 1, 2])
    with col_btn2:
        analyze_btn = st.button("🔍 Analyze Match", type="primary", use_container_width=True)

    if analyze_btn:
        final_resume_text = resume_text
        if uploaded_file:
            with st.spinner("📖 Extracting text from PDF..."):
                final_resume_text = extract_text_from_pdf(uploaded_file)

        if not jd_text or not final_resume_text:
            st.error("⚠️ Please provide both Job Description and Resume to continue.")
        else:
            with st.spinner("🤖 Analyzing with AI... This may take a moment."):
                jd_skills = extract_skills(jd_text)
                res_skills = extract_skills(final_resume_text)
                score, label, color = compute_match_score(jd_skills, res_skills)
                missing = get_missing_skills(jd_skills, res_skills)
                matched = list(set(jd_skills) & set(res_skills))

                # Store in session state
                st.session_state.analysis_done = True
                st.session_state.resume_analysis = {
                    'resume_text': final_resume_text,
                    'jd_text': jd_text,
                    'score': score,
                    'matched': matched,
                    'missing': missing
                }

                # Results Section
                st.markdown("---")
                st.markdown("## 📊 Analysis Results")

                result_col1, result_col2 = st.columns([1, 2], gap="large")

                with result_col1:
                    st.markdown(f"""
                        <div class="score-card">
                            <div class="metric-value">{score}<span style="font-size: 2rem;">/10</span></div>
                            <div class="metric-label">{label}</div>
                        </div>
                    """, unsafe_allow_html=True)

                    st.markdown("<br>", unsafe_allow_html=True)

                    # Quick Stats
                    st.markdown(f"""
                        <div class="modern-card" style="text-align: center; padding: 1.5rem;">
                            <h4 style="margin-bottom: 1rem;">📈 Quick Stats</h4>
                            <p style="margin: 0.5rem 0;"><strong>{len(matched)}</strong> Matched Skills</p>
                            <p style="margin: 0.5rem 0;"><strong>{len(missing)}</strong> Missing Skills</p>
                            <p style="margin: 0.5rem 0;"><strong>{len(jd_skills)}</strong> Total JD Skills</p>
                        </div>
                    """, unsafe_allow_html=True)

                with result_col2:
                    st.markdown("<div class='modern-card'>", unsafe_allow_html=True)
                    st.markdown(f"**Match Progress:** {int((len(matched)/max(len(jd_skills), 1))*100)}% Compatible")
                    st.progress(score / 10)

                    st.markdown("<br>", unsafe_allow_html=True)

                    tip = generate_actionable_tip(jd_text, final_resume_text, matched, missing, score, label)
                    # FIXED: Using proper class for better visibility
                    st.markdown(f"""
                        <div class="insight-box">
                            <h4>💡 AI-Powered Insight</h4>
                            <p>{tip}</p>
                        </div>
                    """, unsafe_allow_html=True)
                    st.markdown("</div>", unsafe_allow_html=True)

                # Skills Breakdown
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("## 🎯 Skills Breakdown")

                skills_col1, skills_col2 = st.columns(2, gap="large")

                with skills_col1:
                    st.markdown("<div class='modern-card'>", unsafe_allow_html=True)
                    render_skill_pills("✅ Matched Skills", matched, "pill-matched")
                    st.markdown("</div>", unsafe_allow_html=True)

                with skills_col2:
                    st.markdown("<div class='modern-card'>", unsafe_allow_html=True)
                    render_skill_pills("⚠️ Skills to Add", missing, "pill-missing")
                    if missing:
                        st.markdown(f"""
                            <p class='helper-text' style='margin-top: 1rem;'>
                                💡 Consider adding these {len(missing)} skills through projects, courses, or certifications.
                            </p>
                        """, unsafe_allow_html=True)
                    st.markdown("</div>", unsafe_allow_html=True)

                # ATS Optimization Tips
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("## 🚀 How to Increase Your ATS Score")

                with st.spinner("Generating personalized ATS optimization tips..."):
                    ats_tips = generate_ats_optimization_tips(jd_text, final_resume_text, score)

                st.markdown("<div class='modern-card'>", unsafe_allow_html=True)
                for i, tip in enumerate(ats_tips, 1):
                    st.markdown(f"{i}. {tip}")
                st.markdown("</div>", unsafe_allow_html=True)

                # Action Items - FIXED
                if score < 7:
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown("""
                        <div class="action-box">
                            <h4>🎯 Recommended Next Steps</h4>
                            <ol>
                                <li>Update your resume with missing high-priority skills</li>
                                <li>Quantify your achievements with specific metrics</li>
                                <li>Tailor your resume summary to match the job description</li>
                                <li>Use the Resume Checker to fix any mistakes</li>
                                <li>Run the analysis again to track improvements</li>
                            </ol>
                        </div>
                    """, unsafe_allow_html=True)


def page_resume_checker():
    """Resume mistake checker and corrections"""
    st.markdown(
        """
        <div class="modern-card hero-card">
            <h1 style="color: white !important; margin-bottom: 0.75rem !important;">✏️ Resume Mistake Checker</h1>
            <p style="color: rgba(255,255,255,0.95) !important; font-size: 1.1rem; margin: 0;">
                Find and fix grammar mistakes, ATS issues, and content problems in your resume.
                Get AI-powered suggestions to make your resume perfect.
            </p>
        </div>
        """, unsafe_allow_html=True
    )

    st.markdown("### 📄 Upload or Paste Your Resume")

    tab_paste, tab_upload = st.tabs(["📝 Paste Text", "📎 Upload PDF"])

    with tab_paste:
        resume_text = st.text_area(
            "Paste your complete resume here",
            height=300,
            placeholder="Paste your full resume text here...\n\nInclude all sections for comprehensive analysis.",
            key="checker_resume_input"
        )
        uploaded_file = None

    with tab_upload:
        uploaded_file = st.file_uploader(
            "Upload your resume PDF",
            type=["pdf"],
            key="checker_pdf_upload"
        )
        if uploaded_file:
            st.success(f"✅ {uploaded_file.name} uploaded!")

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([2, 1, 2])
    with col2:
        check_btn = st.button("🔍 Check Resume", type="primary", use_container_width=True)

    if check_btn:
        final_resume_text = resume_text
        if uploaded_file:
            with st.spinner("📖 Extracting text from PDF..."):
                final_resume_text = extract_text_from_pdf(uploaded_file)

        if not final_resume_text or len(final_resume_text.strip()) < 50:
            st.error("⚠️ Please provide resume text for analysis.")
        else:
            with st.spinner("🤖 Analyzing your resume... This may take a moment."):
                # Basic analysis
                analysis = analyze_resume_issues(final_resume_text)

                # AI-powered corrections
                ai_corrections = get_ai_resume_corrections(
                    final_resume_text, 
                    analysis['issues'] + analysis['warnings']
                )

                # Display Results
                st.markdown("---")
                st.markdown("## 📊 Resume Analysis Report")

                # Summary Cards
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"""
                        <div class="modern-card" style="text-align: center; background: #fef2f2;">
                            <h2 style="color: #dc2626 !important; font-size: 3rem; margin: 0;">{len(analysis['issues'])}</h2>
                            <p style="color: #991b1b !important; font-weight: 600; margin: 0.5rem 0 0 0;">Critical Issues</p>
                        </div>
                    """, unsafe_allow_html=True)

                with col2:
                    st.markdown(f"""
                        <div class="modern-card" style="text-align: center; background: #fffbeb;">
                            <h2 style="color: #d97706 !important; font-size: 3rem; margin: 0;">{len(analysis['warnings'])}</h2>
                            <p style="color: #92400e !important; font-weight: 600; margin: 0.5rem 0 0 0;">Warnings</p>
                        </div>
                    """, unsafe_allow_html=True)

                with col3:
                    st.markdown(f"""
                        <div class="modern-card" style="text-align: center; background: #f0fdf4;">
                            <h2 style="color: #16a34a !important; font-size: 3rem; margin: 0;">{len(analysis['suggestions'])}</h2>
                            <p style="color: #166534 !important; font-weight: 600; margin: 0.5rem 0 0 0;">Good Points</p>
                        </div>
                    """, unsafe_allow_html=True)

                # Issues and Fixes
                st.markdown("<br>", unsafe_allow_html=True)

                col_left, col_right = st.columns(2, gap="large")

                with col_left:
                    st.markdown("### 🚨 Issues Found")

                    if analysis['issues']:
                        for issue in analysis['issues']:
                            st.markdown(f"""
                                <div class="issue-card">
                                    <p style="margin: 0;"><strong>❌ {issue}</strong></p>
                                </div>
                            """, unsafe_allow_html=True)
                    else:
                        st.markdown("<div class='fix-card'><p style='margin: 0;'>✅ No critical issues found!</p></div>", unsafe_allow_html=True)

                    if analysis['warnings']:
                        st.markdown("<br>", unsafe_allow_html=True)
                        st.markdown("#### ⚠️ Warnings")
                        for warning in analysis['warnings']:
                            st.markdown(f"""
                                <div class="warning-card">
                                    <p style="margin: 0;">⚠️ {warning}</p>
                                </div>
                            """, unsafe_allow_html=True)

                with col_right:
                    st.markdown("### ✅ What's Working Well")

                    if analysis['suggestions']:
                        for suggestion in analysis['suggestions']:
                            st.markdown(f"""
                                <div class="fix-card">
                                    <p style="margin: 0;">✅ {suggestion}</p>
                                </div>
                            """, unsafe_allow_html=True)
                    else:
                        st.info("Add more details to see positive feedback!")

                # AI-Powered Corrections
                st.markdown("<br><br>", unsafe_allow_html=True)
                st.markdown("## 🤖 AI-Powered Corrections & Suggestions")

                tab1, tab2, tab3 = st.tabs(["✏️ Grammar & Language", "🎯 ATS Optimization", "💡 Content Improvements"])

                with tab1:
                    st.markdown("<div class='modern-card'>", unsafe_allow_html=True)
                    for i, fix in enumerate(ai_corrections['grammar_fixes'], 1):
                        st.markdown(f"{i}. {fix}")
                    st.markdown("</div>", unsafe_allow_html=True)

                with tab2:
                    st.markdown("<div class='modern-card'>", unsafe_allow_html=True)
                    for i, improvement in enumerate(ai_corrections['ats_improvements'], 1):
                        st.markdown(f"{i}. {improvement}")
                    st.markdown("</div>", unsafe_allow_html=True)

                with tab3:
                    st.markdown("<div class='modern-card'>", unsafe_allow_html=True)
                    for i, suggestion in enumerate(ai_corrections['content_suggestions'], 1):
                        st.markdown(f"{i}. {suggestion}")
                    st.markdown("</div>", unsafe_allow_html=True)

                # Action Plan - FIXED
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("""
                    <div class="action-box">
                        <h4>📋 Action Plan</h4>
                        <ol>
                            <li>Fix all critical issues highlighted in red</li>
                            <li>Address warnings to improve overall quality</li>
                            <li>Implement AI-suggested grammar corrections</li>
                            <li>Apply ATS optimization recommendations</li>
                            <li>Enhance content based on suggestions</li>
                            <li>Run the ATS Score Analyzer to check compatibility with jobs</li>
                        </ol>
                    </div>
                """, unsafe_allow_html=True)


def page_career_qa():
    st.markdown(
        """
        <div class="modern-card hero-card">
            <h1 style="color: white !important; margin-bottom: 0.75rem !important;">🎓 Career Mentor AI</h1>
            <p style="color: rgba(255,255,255,0.95) !important; font-size: 1.1rem; margin: 0;">
                Get personalized career guidance, learning roadmaps, and expert advice. 
                Your AI-powered career coach is here to help.
            </p>
        </div>
        """, unsafe_allow_html=True
    )

    # Popular Topics
    st.markdown("### 💬 Popular Topics")

    topic_cols = st.columns(3)
    suggested_questions = [
        "How do I become a Data Scientist?",
        "What's the Frontend Developer roadmap?",
        "Best way to learn Machine Learning?",
        "How to transition to Full Stack?",
        "Skills needed for Data Analyst role?",
        "How to prepare for tech interviews?"
    ]

    for idx, q in enumerate(suggested_questions):
        with topic_cols[idx % 3]:
            if st.button(q, key=f"suggest_{idx}", use_container_width=True):
                st.session_state['suggested_q'] = q

    st.markdown("<br>", unsafe_allow_html=True)

    # Main Question Input
    default_q = st.session_state.get('suggested_q', '')
    question = st.text_input(
        "💭 Ask your career question",
        value=default_q,
        placeholder="e.g., How do I break into data science with no experience?",
        help="Ask anything about career paths, skills, learning resources, or job search strategies"
    )

    # Clear suggestion after use
    if 'suggested_q' in st.session_state:
        del st.session_state['suggested_q']

    col1, col2, col3 = st.columns([2, 1, 2])
    with col2:
        ask_btn = st.button("🤖 Get Advice", type="primary", use_container_width=True)

    if ask_btn and question:
        with st.spinner("🧠 Thinking... Generating personalized advice..."):
            answer = generate_career_answer(question)

            st.markdown("<br>", unsafe_allow_html=True)
            # FIXED: Using proper class for better visibility
            st.markdown(f"""
                <div class="advice-box">
                    <h3>🤖 Expert Advice</h3>
                    <div style="margin-top: 1rem;">
                        {answer}
                    </div>
                </div>
            """, unsafe_allow_html=True)

            # Follow-up suggestions
            st.markdown("""
                <div class="modern-card" style="margin-top: 1rem;">
                    <h4 style="margin-bottom: 0.75rem;">💡 Related Questions</h4>
                    <p class="helper-text">Try asking about:</p>
                    <ul style="color: #64748b; margin: 0.5rem 0;">
                        <li>Specific learning resources or courses</li>
                        <li>Salary expectations for your target role</li>
                        <li>How to build a portfolio for your field</li>
                        <li>Common interview questions and preparation tips</li>
                    </ul>
                </div>
            """, unsafe_allow_html=True)

    elif ask_btn:
        st.warning("⚠️ Please enter a question to get started.")

    # Knowledge Base Preview
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("### 📚 Explore Career Paths")

    role_cols = st.columns(len(ROLES_KB))
    for idx, role in enumerate(ROLES_KB):
        with role_cols[idx]:
            with st.expander(f"**{role['name'].title()}**"):
                st.markdown(f"**Core Skills:**")
                st.markdown(", ".join(role['skills'][:5]) + "...")
                st.markdown(f"<p class='helper-text'>Click 'Get Advice' above and ask about this role!</p>", unsafe_allow_html=True)


# --- MAIN APP LAYOUT ---
with st.sidebar:
    st.markdown("<div class='sidebar-title'>CAREER COMPASS</div>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #64748b; font-size: 0.85rem; margin-top: -0.5rem;'>Your AI Career Assistant</p>", unsafe_allow_html=True)

    st.markdown("---")

    page = st.radio(
        "🧭 Navigate",
        ["ATS Score Analyzer", "Resume Mistake Checker", "Career Mentor AI"],
        label_visibility="collapsed"
    )

    st.markdown("---")

    # Theme Toggle
    theme_icon = "🌙" if st.session_state.theme == 'light' else "☀️"
    theme_text = "Dark Mode" if st.session_state.theme == 'light' else "Light Mode"

    if st.button(f"{theme_icon} {theme_text}", use_container_width=True):
        toggle_theme()
        st.rerun()

    st.markdown("---")

    # Info Section
    with st.expander("ℹ️ About This Tool"):
        st.markdown("""
        **Career Compass** helps you:
        - 🎯 Optimize resumes for ATS systems
        - ✏️ Fix grammar and content mistakes
        - 📊 Identify skill gaps
        - 🚀 Get AI-powered career advice
        - 📈 Track your progress

        Built with ❤️ using Streamlit & Gemini AI
        """)

    # Quick Tips
    with st.expander("💡 Quick Tips"):
        st.markdown("""
        **For Best Results:**
        - Use complete resume text
        - Include all sections
        - Check against real job descriptions
        - Implement suggestions iteratively
        - Re-run analysis after changes
        """)

    # Footer
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.caption(f"🎨 Theme: {st.session_state.theme.title()}")
    st.caption("v2.6 | Fixed UI/UX Issues")


# Route to Pages
if page == "ATS Score Analyzer":
    page_job_match()
elif page == "Resume Mistake Checker":
    page_resume_checker()
else:
    page_career_qa()
