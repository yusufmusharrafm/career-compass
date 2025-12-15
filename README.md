🚀 Career Compass
🧭 AI-Powered Career Guidance & Resume Optimization Platform

Career Compass is a professional AI-driven career assistant built using Streamlit and Google Gemini AI.
It helps job seekers optimize resumes for Applicant Tracking Systems (ATS), identify skill gaps, and receive personalized career advice.

✨ Why Career Compass?

🔍 Struggling to pass ATS filters?
📄 Unsure why your resume gets rejected?
🎯 Not sure what skills you’re missing for a job?

👉 Career Compass gives you clarity, scores, and actionable guidance — instantly.

🧠 Key Features
📊 Job Match Analyzer (ATS Optimizer)

✅ ATS Match Score (0–10)

🔎 Matched & Missing Skills Detection

🏷️ Score Grading

🟢 Excellent (8+)

🔵 Good (6–8)

🟡 Fair (4–6)

🔴 Needs Work (<4)

🎨 Color-coded visual feedback

💡 AI-generated improvement tips

📝 Resume Quality Checker

✍️ Grammar & spelling issue detection

🤖 ATS optimization checks:

Personal pronouns

Weak/soft language

Missing metrics & numbers

📈 Action verb & achievement analysis

📏 Resume length validation (Ideal: 200–800 words)

🤝 Career Mentor AI

💬 AI-powered career Q&A using Google Gemini

📌 Suggested questions for quick guidance

🎯 Context-aware, personalized responses

📂 PDF Resume Upload

📄 Upload PDF resumes directly

🔍 Automatic text extraction using PyPDF

⚡ Instant analysis

🎨 UI & Theme Customization

🌗 Light / Dark mode toggle

💎 Modern glassmorphism UI

🌈 Gradient backgrounds & smooth animations

🖋️ Professional typography

🔄 Application Flow (How It Works)
┌──────────────┐
│  User Input  │
│ (Resume + JD)│
└──────┬───────┘
       │
       ▼
┌────────────────────┐
│ Resume Text Parser │
│   (PDF / Text)     │
└──────┬─────────────┘
       │
       ▼
┌────────────────────┐
│ Skill Matching     │
│ ATS Score Engine   │
└──────┬─────────────┘
       │
       ▼
┌────────────────────┐
│ Gemini AI Analysis │
│ Suggestions & Tips │
└──────┬─────────────┘
       │
       ▼
┌────────────────────┐
│ Visual Dashboard   │
│ Scores & Feedback  │
└────────────────────┘

🧰 Tech Stack Explained
🖥️ Frontend

Streamlit

Rapid UI development

Interactive dashboards

Lightweight & Python-friendly

🧠 AI Engine

Google Generative AI (Gemini)

Resume improvement suggestions

Career Q&A & mentoring

Context-aware responses

Models Used

gemini-1.5-flash

gemini-pro

📄 PDF Processing

PyPDF

Extracts text from uploaded resumes

Enables instant resume parsing

🔐 Environment Management

python-dotenv

Secure API key handling

Cleaner configuration management

🐍 Language

Python 3.8+

Core logic

AI integration

Text analysis

⚙️ Installation & Setup
✅ Prerequisites
python --version
# Python 3.8 or higher

📥 Setup Steps
1️⃣ Clone the repository
git clone https://github.com/yusufmusharrafm/career-compass-streamlit.git
cd career-compass-streamlit

2️⃣ Create virtual environment (recommended)
python -m venv venv


Activate

Windows:

venv\Scripts\activate


Linux / Mac:

source venv/bin/activate

3️⃣ Install dependencies
pip install -r requirements.txt


or

pip install streamlit pypdf python-dotenv google-generativeai

🔑 Configure Gemini API Key

Create a .env file:

GEMINI_API_KEY=your_api_key_here


🔗 Get API Key:
👉 https://aistudio.google.com/app/apikey

▶️ Run the Application
streamlit run app.py


📍 Open in browser:
http://localhost:8501

📁 Project Structure
career-compass-streamlit/
│
├── app.py              # Main Streamlit application
├── requirements.txt    # Dependencies
├── .env                # API keys
├── README.md           # Documentation
└── venv/               # Virtual environment (optional)

🧪 Usage Guide
🔍 Analyze Resume Match

Open Job Match Analyzer

Upload or paste resume

Paste job description

Click Analyze Match

Review:

ATS score

Skill gaps

AI suggestions

📝 Check Resume Quality

Go to Resume Quality Checker

Upload or paste resume

Click Check Resume

Review grammar, ATS, and content insights

💬 Get Career Advice

Open Career Mentor

Ask a question or select suggestions

Click Get Advice

Receive AI-generated guidance

⚙️ Customization
🛠️ Add More Skills
SKILL_LIST = [
  "python", "java", "react", "docker", "aws"
]

📊 Adjust Scoring Thresholds
if score >= 8:
    label = "Excellent Match"
elif score >= 6:
    label = "Good Match"

🤖 Change AI Model
model = genai.GenerativeModel("gemini-1.5-flash")
# or "gemini-pro"

🧯 Troubleshooting
❌ API Key Issues

Ensure .env is in project root

No quotes or spaces in key

Use:

load_dotenv(override=True)

❌ Model Not Found
python -c "import google.generativeai as genai; print(genai.list_models())"

❌ PDF Parsing Issues

Some scanned PDFs may fail

Try copy-paste as fallback

🔮 Future Enhancements

📄 Resume templates

🏭 Industry-specific skill suggestions

✉️ Cover letter generator

🔗 LinkedIn profile optimizer

🎤 Interview preparation

📌 Job application tracker
