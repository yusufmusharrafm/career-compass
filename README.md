# 🚀 Career Compass  
### 🧭 AI-Powered Career Guidance & Resume Optimization Tool

Career Compass is a professional **AI-powered career guidance platform** built with **Streamlit** and **Google Gemini AI**.  
It helps job seekers optimize resumes for **Applicant Tracking Systems (ATS)** and receive **personalized career advice**.

---

## ✨ Overview

Career Compass analyzes resumes against job descriptions to:
- Calculate ATS match scores
- Identify skill gaps
- Detect common resume mistakes
- Provide AI-generated improvement suggestions

---

## 🔑 Features

### 📊 Job Match Analyzer
- ATS score calculation (0–10)
- Matched and missing skills identification
- Score grading:
  - 🟢 Excellent (8+)
  - 🔵 Good (6–8)
  - 🟡 Fair (4–6)
  - 🔴 Needs Work (<4)
- Color-coded visual feedback
- AI-generated actionable tips

---

### 📝 Resume Quality Checker
- Grammar and spelling checks
- ATS optimization analysis
- Detection of:
  - Personal pronouns
  - Weak language
  - Missing metrics and numbers
- Action verb and content quality analysis
- Resume length validation (ideal: 200–800 words)

---

### 🤖 Career Mentor AI
- AI-powered career Q&A using Google Gemini
- Suggested career questions
- Context-aware, personalized guidance

---

### 📄 PDF Resume Upload
- Upload PDF resumes
- Automatic text extraction
- Instant analysis

---

### 🎨 UI & Theme
- Light and Dark mode
- Modern glassmorphism design
- Smooth animations
- Professional typography

---

## 🔄 Application Flow

```mermaid
flowchart TD
    A[Upload / Paste Resume] --> B[Paste Job Description]
    B --> C[Resume Text Parsing]
    C --> D[Skill Matching Engine]
    D --> E[ATS Score Calculation]
    E --> F[Gemini AI Analysis]
    F --> G[Visual Results & Suggestions]
```

---

## 🧰 Tech Stack

### Frontend
- **Streamlit** – Interactive web UI

### AI Engine
- **Google Generative AI (Gemini 1.5 Flash / Gemini Pro)**

### PDF Processing
- **PyPDF** – Resume text extraction

### Environment Management
- **python-dotenv** – Secure API key handling

### Language
- **Python 3.8+**

---

## ⚙️ Installation

### Prerequisites
```bash
python --version
```
(Python 3.8 or higher)

---

### Setup Steps

Clone the project:
```bash
git clone https://github.com/your-username/career-compass-streamlit.git
cd career-compass-streamlit
```

Create virtual environment (recommended):
```bash
python -m venv venv
```

Activate environment:

**Windows**
```bash
venv\Scripts\activate
```

**Linux / Mac**
```bash
source venv/bin/activate
```

Install dependencies:
```bash
pip install -r requirements.txt
```

---

## 🔑 Configure Gemini API Key

Create a `.env` file in the project root:
```bash
GEMINI_API_KEY=your_api_key_here
```

Get your API key from:  
https://aistudio.google.com/app/apikey

---

## ▶️ Run the Application

```bash
streamlit run app.py
```

Open in browser:  
http://localhost:8501

---

## 📁 Project Structure

```text
career-compass-streamlit/
├── app.py
├── requirements.txt
├── .env
├── README.md
└── venv/
```

---

## ⚙️ Customization

### Add More Skills
```python
SKILL_LIST = ["python", "java", "react", "docker", "aws"]
```

### Change Gemini Model
```python
model = genai.GenerativeModel("gemini-1.5-flash")
```

---

## 🧯 Troubleshooting

- Ensure `.env` file is in root directory  
- No quotes or spaces in API key  
- Some scanned PDFs may not parse correctly  

---

## 🚀 Future Enhancements

- Resume templates
- Industry-specific skill suggestions
- Cover letter generator
- LinkedIn profile optimizer
- Interview preparation module
- Job application tracker

---

## 📜 License

MIT License
