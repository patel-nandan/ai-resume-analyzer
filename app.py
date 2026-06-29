"""AI Resume Analyzer & Job Matcher — Flask application."""

import os
import uuid
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from werkzeug.utils import secure_filename

from services.ai_analyzer import analyze_resume, log_api_key_diagnostics
from services.resume_parser import allowed_file, extract_resume_text

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
UPLOAD_FOLDER = BASE_DIR / "uploads"
UPLOAD_FOLDER.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {"pdf", "docx"}
MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")


@app.route("/", methods=["GET"])
def index():
    """Render the homepage."""
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    """Accept resume file and job description, return analysis JSON."""
    resume_file = request.files.get("resume")
    job_description = request.form.get("job_description", "").strip()

    if not resume_file or not resume_file.filename:
        return jsonify({"error": "Please upload a resume file (PDF or DOCX)."}), 400

    if not allowed_file(resume_file.filename):
        return jsonify({"error": "Invalid file type. Only PDF and DOCX files are allowed."}), 400

    if not job_description:
        return jsonify({"error": "Please paste a job description."}), 400

    if len(job_description) < 50:
        return jsonify({"error": "Job description is too short. Please provide more detail."}), 400

    filename = secure_filename(resume_file.filename)
    unique_name = f"{uuid.uuid4().hex}_{filename}"
    file_path = UPLOAD_FOLDER / unique_name

    try:
        resume_file.save(file_path)

        resume_text, parse_error = extract_resume_text(str(file_path), filename)
        if parse_error:
            return jsonify({"error": parse_error}), 400

        analysis = analyze_resume(resume_text, job_description)

        response = {
            "success": True,
            "filename": filename,
            "analysis": analysis,
        }

        api_error = analysis.pop("api_error", None)
        if api_error:
            response["warning"] = api_error
            print("GROQ API ERROR:", api_error)

        if analysis.get("demo_mode"):
            response["message"] = (
                "Running in demo mode. Add GROQ_API_KEY to your .env file for full AI analysis."
            )

        return jsonify(response)

    except Exception as exc:
        return jsonify({"error": f"Something went wrong: {exc}"}), 500

    finally:
        if file_path.exists():
            file_path.unlink()


if __name__ == "__main__":
    log_api_key_diagnostics()

    debug = os.getenv("FLASK_DEBUG", "True").lower() in ("1", "true", "yes")
    port = int(os.environ.get("PORT", 5001))

    app.run(
        debug=debug,
        host="0.0.0.0",
        port=port
    )
