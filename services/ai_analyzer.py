"""Analyze resumes against job descriptions using the Groq API."""

import json
import logging
import os
import re
from pathlib import Path
from typing import Any, Dict

from dotenv import load_dotenv
from groq import Groq

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

logger = logging.getLogger(__name__)

DEFAULT_MODEL = "llama-3.3-70b-versatile"

ANALYSIS_SCHEMA = {
    "match_percentage": 0,
    "ats_score": 0,
    "matching_skills": [],
    "missing_skills": [],
    "strengths": [],
    "weaknesses": [],
    "keyword_suggestions": [],
    "resume_improvement_suggestions": [],
    "job_fit_summary": "",
    "final_recommendation": "",
}


def _sanitize_api_key(raw_key: str) -> str:
    """Normalize GROQ_API_KEY values from .env."""
    api_key = (raw_key or "").strip().strip('"').strip("'")
    if not api_key or api_key == "your_groq_api_key_here":
        return ""

    if api_key.startswith("GROQ_API_KEY="):
        api_key = api_key[len("GROQ_API_KEY="):]

    return api_key.strip()


def log_api_key_diagnostics() -> None:
    """Print safe diagnostics about the loaded API key (never the full key)."""
    raw = os.getenv("GROQ_API_KEY") or ""
    key = _sanitize_api_key(raw)

    print("=== Groq API Key Diagnostics ===")
    print(f"  .env loaded: {Path(__file__).resolve().parent.parent / '.env'}")
    print(f"  Key present: {bool(key)}")
    print(f"  Key length: {len(key)}")
    print(f"  Has leading/trailing whitespace: {raw != raw.strip() if raw else False}")
    print(f"  Has newline chars: {any(c in raw for c in ('\\n', '\\r')) if raw else False}")
    print(f"  Model: {os.getenv('GROQ_MODEL', DEFAULT_MODEL)}")
    print("================================")


def _build_prompt(resume_text: str, job_description: str) -> str:
    """Build the analysis prompt sent to Groq."""
    return f"""
Compare the following resume with the job description and provide a detailed analysis.

Return ONLY valid JSON with exactly these keys (no markdown, no extra text):
{{
  "match_percentage": <integer 0-100>,
  "ats_score": <integer 0-100>,
  "matching_skills": [<list of skills found in both resume and job description>],
  "missing_skills": [<list of important skills in job description but missing from resume>],
  "strengths": [<list of resume strengths for this role>],
  "weaknesses": [<list of resume weaknesses for this role>],
  "keyword_suggestions": [<list of ATS keywords to add to the resume>],
  "resume_improvement_suggestions": [<list of actionable resume improvement tips>],
  "job_fit_summary": "<2-3 sentence summary of overall fit>",
  "final_recommendation": "<clear recommendation: Apply, Apply with improvements, or Consider other roles>"
}}

Rules:
- Be specific and practical.
- Base your analysis only on the provided resume and job description.
- matching_skills and missing_skills should each have 3-8 items when possible.
- strengths, weaknesses, keyword_suggestions, and resume_improvement_suggestions should each have 3-6 items.

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}
""".strip()


def _extract_json(text: str) -> Dict[str, Any]:
    """Extract and parse JSON from the model response."""
    cleaned = text.strip()

    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)

    return json.loads(cleaned)


def _normalize_result(data: Dict[str, Any]) -> Dict[str, Any]:
    """Ensure the analysis result has the expected shape and types."""
    result = dict(ANALYSIS_SCHEMA)

    result["match_percentage"] = max(0, min(100, int(data.get("match_percentage", 0))))
    result["ats_score"] = max(0, min(100, int(data.get("ats_score", 0))))

    for key in (
        "matching_skills",
        "missing_skills",
        "strengths",
        "weaknesses",
        "keyword_suggestions",
        "resume_improvement_suggestions",
    ):
        value = data.get(key, [])
        if isinstance(value, list):
            result[key] = [str(item).strip() for item in value if str(item).strip()]
        elif value:
            result[key] = [str(value).strip()]

    result["job_fit_summary"] = str(data.get("job_fit_summary", "")).strip()
    result["final_recommendation"] = str(data.get("final_recommendation", "")).strip()

    if not result["job_fit_summary"]:
        result["job_fit_summary"] = "Analysis completed, but no summary was returned."

    if not result["final_recommendation"]:
        result["final_recommendation"] = "Review the detailed analysis before applying."

    return result


def get_demo_analysis(resume_text: str, job_description: str) -> Dict[str, Any]:
    """
    Return a demo analysis when no Groq API key is configured.
    Uses simple keyword matching so the app remains fully usable offline.
    """
    resume_lower = resume_text.lower()
    job_lower = job_description.lower()

    common_skills = [
        "python",
        "javascript",
        "java",
        "react",
        "node.js",
        "sql",
        "aws",
        "docker",
        "kubernetes",
        "git",
        "agile",
        "scrum",
        "communication",
        "leadership",
        "problem solving",
        "machine learning",
        "data analysis",
        "excel",
        "html",
        "css",
        "flask",
        "django",
        "rest api",
        "typescript",
        "project management",
        "teamwork",
        "analytics",
        "cloud",
        "testing",
    ]

    matching = [skill for skill in common_skills if skill in resume_lower and skill in job_lower]
    missing = [skill for skill in common_skills if skill in job_lower and skill not in resume_lower]

    if not matching:
        matching = ["General professional experience", "Relevant background"]

    if not missing:
        missing = ["Role-specific keywords from the job description"]

    match_score = min(95, 45 + len(matching) * 8)
    ats_score = min(90, 40 + len(matching) * 7)

    return {
        "match_percentage": match_score,
        "ats_score": ats_score,
        "matching_skills": matching[:8],
        "missing_skills": missing[:8],
        "strengths": [
            "Resume contains relevant professional content",
            "Demonstrates transferable skills for the target role",
            "Provides a foundation that can be tailored to this job",
        ],
        "weaknesses": [
            "Some important job keywords may be missing",
            "Resume could be better aligned with the job description",
            "Quantifiable achievements could be highlighted more clearly",
        ],
        "keyword_suggestions": missing[:6] if missing else ["Add keywords from the job posting"],
        "resume_improvement_suggestions": [
            "Mirror important keywords from the job description naturally",
            "Add measurable results (numbers, percentages, impact)",
            "Tailor your summary to match the role's top requirements",
            "Place the most relevant skills near the top of your resume",
        ],
        "job_fit_summary": (
            "This is a demo analysis because no Groq API key was configured. "
            "The app used basic keyword matching to estimate fit. "
            "Add your GROQ_API_KEY in the .env file for full AI-powered analysis."
        ),
        "final_recommendation": (
            "Apply with improvements"
            if match_score >= 60
            else "Consider tailoring your resume before applying"
        ),
        "demo_mode": True,
    }


def analyze_resume(resume_text: str, job_description: str) -> Dict[str, Any]:
    """
    Analyze a resume against a job description using Groq.

    Falls back to demo mode only when GROQ_API_KEY is not set.
    """
    api_key = _sanitize_api_key(os.getenv("GROQ_API_KEY"))

    if not api_key:
        result = get_demo_analysis(resume_text, job_description)
        result["demo_mode"] = True
        return result

    model_name = os.getenv("GROQ_MODEL", DEFAULT_MODEL)

    try:
        client = Groq(api_key=api_key)
        prompt = _build_prompt(resume_text, job_description)

        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert ATS resume analyzer. Return only valid JSON.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            response_format={"type": "json_object"},
        )

        logger.info("Groq API response received for model %s", model_name)
        print("GROQ RESPONSE:", response)

        raw_text = response.choices[0].message.content
        if not raw_text:
            raise ValueError("Empty response from Groq API.")

        print("GROQ RAW TEXT:", raw_text)

        parsed = _extract_json(raw_text)
        print("GROQ PARSED:", parsed)

        result = _normalize_result(parsed)
        result["demo_mode"] = False
        return result

    except Exception as exc:
        print("GROQ API EXCEPTION:", type(exc).__name__, exc)
        logger.exception("Groq API call failed")

        demo = get_demo_analysis(resume_text, job_description)
        demo["demo_mode"] = False
        demo["api_error"] = f"Groq API error — showing demo results: {exc}"
        demo["job_fit_summary"] = (
            "Groq AI analysis could not be completed. "
            "Showing keyword-based fallback results instead."
        )
        return demo
