# AI Resume Analyzer & Job Matcher

A beginner-friendly web app that compares your resume against a job description using Groq AI. Upload a PDF or DOCX resume, paste a job posting, and get instant feedback on match score, ATS compatibility, skills gaps, and improvement tips.

## Features

- Upload resume in **PDF** or **DOCX** format
- Paste any job description for comparison
- AI-powered analysis via **Groq API**
- Results dashboard with:
  - Match percentage
  - ATS score
  - Matching skills
  - Missing skills
  - Strengths & weaknesses
  - Keyword suggestions
  - Resume improvement suggestions
  - Job fit summary
  - Final recommendation
- **Demo mode** works without an API key (uses keyword matching)
- Modern, responsive UI with drag-and-drop upload

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python Flask |
| LLM | Groq API (Llama 3.3 70B) |
| PDF parsing | pdfplumber |
| DOCX parsing | python-docx |
| Config | python-dotenv |

## Project Structure

```
resume-analyzer/
├── app.py                  # Flask server & routes
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
├── README.md
├── services/
│   ├── resume_parser.py    # PDF/DOCX text extraction
│   └── ai_analyzer.py      # Groq AI analysis
├── templates/
│   └── index.html          # Main page
├── static/
│   ├── style.css           # Styles
│   └── script.js           # Frontend logic
└── uploads/                # Temporary file storage
```

## Quick Start

### 1. Prerequisites

- Python 3.9 or newer
- pip (Python package manager)

### 2. Clone or navigate to the project

```bash
cd resume-analyzer
```

### 3. Create a virtual environment (recommended)

```bash
python3 -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and add your Groq API key:

```
GROQ_API_KEY=your_actual_api_key_here
```

Get a free API key at: https://console.groq.com/keys

Optional — change the model (default is `llama-3.3-70b-versatile`):

```
GROQ_MODEL=llama-3.3-70b-versatile
```

> **Note:** The app runs in **demo mode** without a valid API key. Demo mode uses basic keyword matching instead of full AI analysis.

### 6. Run the app

```bash
python app.py
```

Open your browser and go to: **http://localhost:5001**

## API Endpoints

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/` | Renders the homepage |
| POST | `/analyze` | Accepts resume file + job description, returns JSON analysis |

### POST /analyze

**Form fields:**
- `resume` — PDF or DOCX file (max 10 MB)
- `job_description` — Plain text job posting (min 50 characters)

**Success response:**

```json
{
  "success": true,
  "filename": "my_resume.pdf",
  "analysis": {
    "match_percentage": 78,
    "ats_score": 72,
    "matching_skills": ["Python", "Flask"],
    "missing_skills": ["AWS"],
    "strengths": ["..."],
    "weaknesses": ["..."],
    "keyword_suggestions": ["..."],
    "resume_improvement_suggestions": ["..."],
    "job_fit_summary": "...",
    "final_recommendation": "Apply with improvements",
    "demo_mode": false
  }
}
```

## How It Works

1. User uploads a resume and pastes a job description on the frontend.
2. Flask receives the file and validates type and size.
3. `resume_parser.py` extracts plain text from PDF (pdfplumber) or DOCX (python-docx).
4. `ai_analyzer.py` sends the resume text and job description to Groq with a structured JSON prompt.
5. If no API key is set, a demo analysis is returned using keyword matching.
6. Results are displayed in a responsive dashboard on the frontend.
7. Uploaded files are deleted immediately after processing.

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` inside your virtual environment |
| Empty text from PDF | The PDF may be scanned/image-based; try a text-based PDF or DOCX |
| Demo mode always on | Set a valid `GROQ_API_KEY` in your `.env` file |
| Port 5001 in use | Change the port in `app.py`: `app.run(port=5002)` |

## License

MIT — free to use for learning and personal projects.
# ai_resume_analyser
# ai-resume-analyzer
