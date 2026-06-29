/**
 * AI Resume Analyzer — Frontend logic
 */

const form = document.getElementById("analyze-form");
const resumeInput = document.getElementById("resume");
const jobDescriptionInput = document.getElementById("job-description");
const dropzone = document.getElementById("dropzone");
const fileNameDisplay = document.getElementById("file-name");
const analyzeBtn = document.getElementById("analyze-btn");
const resetBtn = document.getElementById("reset-btn");
const errorMessage = document.getElementById("error-message");
const infoMessage = document.getElementById("info-message");
const loadingSection = document.getElementById("loading");
const resultsSection = document.getElementById("results");

const ALLOWED_TYPES = [
  "application/pdf",
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
];
const ALLOWED_EXTENSIONS = [".pdf", ".docx"];

function hideElement(el) {
  el.classList.add("hidden");
}

function showElement(el) {
  el.classList.remove("hidden");
}

function showError(message) {
  errorMessage.textContent = message;
  showElement(errorMessage);
  hideElement(infoMessage);
}

function showInfo(message) {
  infoMessage.textContent = message;
  showElement(infoMessage);
}

function clearMessages() {
  hideElement(errorMessage);
  hideElement(infoMessage);
  errorMessage.textContent = "";
  infoMessage.textContent = "";
}

function isValidFile(file) {
  if (!file) return false;

  const name = file.name.toLowerCase();
  const hasValidExtension = ALLOWED_EXTENSIONS.some((ext) => name.endsWith(ext));
  const hasValidType = ALLOWED_TYPES.includes(file.type) || file.type === "";

  return hasValidExtension && hasValidType;
}

function updateFileName(file) {
  if (file) {
    fileNameDisplay.textContent = file.name;
    dropzone.classList.add("has-file");
  } else {
    fileNameDisplay.textContent = "No file selected";
    dropzone.classList.remove("has-file");
  }
}

function setLoading(isLoading) {
  analyzeBtn.disabled = isLoading;
  resetBtn.disabled = isLoading;

  if (isLoading) {
    showElement(loadingSection);
    hideElement(resultsSection);
    analyzeBtn.querySelector(".btn-text").textContent = "Analyzing…";
  } else {
    hideElement(loadingSection);
    analyzeBtn.querySelector(".btn-text").textContent = "Analyze Resume";
  }
}

function setScoreRing(elementId, value) {
  const ring = document.getElementById(elementId);
  const label = document.getElementById(elementId === "match-ring" ? "match-percentage" : "ats-score");
  const score = Math.max(0, Math.min(100, Number(value) || 0));

  ring.style.setProperty("--score", score);
  label.textContent = `${score}%`;
}

function renderList(listId, items, emptyText, mode = "bullet") {
  const list = document.getElementById(listId);
  list.innerHTML = "";

  if (!items || items.length === 0) {
    const li = document.createElement("li");
    li.className = "empty-state";
    li.textContent = emptyText;
    list.appendChild(li);
    return;
  }

  items.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    list.appendChild(li);
  });

  if (mode === "tags") {
    list.classList.add("tag-list");
  }
}

function displayResults(data) {
  const analysis = data.analysis;

  document.getElementById("results-filename").textContent = data.filename
    ? `Analyzed: ${data.filename}`
    : "";

  setScoreRing("match-ring", analysis.match_percentage);
  setScoreRing("ats-ring", analysis.ats_score);

  document.getElementById("final-recommendation").textContent =
    analysis.final_recommendation || "No recommendation available.";
  document.getElementById("job-fit-summary").textContent =
    analysis.job_fit_summary || "";

  renderList("matching-skills", analysis.matching_skills, "No matching skills identified.", "tags");
  renderList("missing-skills", analysis.missing_skills, "No major skill gaps detected.", "tags");
  renderList("strengths", analysis.strengths, "No strengths listed.");
  renderList("weaknesses", analysis.weaknesses, "No weaknesses listed.");
  renderList("keyword-suggestions", analysis.keyword_suggestions, "No keyword suggestions.", "tags");
  renderList(
    "resume-improvements",
    analysis.resume_improvement_suggestions,
    "No improvement suggestions."
  );

  if (data.warning) {
    showInfo(data.warning);
  } else if (data.message) {
    showInfo(data.message);
  }

  showElement(resultsSection);
  resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });
}

function validateForm() {
  clearMessages();

  const file = resumeInput.files[0];
  const jobDescription = jobDescriptionInput.value.trim();

  if (!file) {
    showError("Please upload a resume file (PDF or DOCX).");
    return false;
  }

  if (!isValidFile(file)) {
    showError("Invalid file type. Only PDF and DOCX files are allowed.");
    return false;
  }

  if (file.size > 10 * 1024 * 1024) {
    showError("File is too large. Maximum size is 10 MB.");
    return false;
  }

  if (!jobDescription) {
    showError("Please paste a job description.");
    jobDescriptionInput.focus();
    return false;
  }

  if (jobDescription.length < 50) {
    showError("Job description is too short. Please provide at least 50 characters.");
    jobDescriptionInput.focus();
    return false;
  }

  return true;
}

async function handleSubmit(event) {
  event.preventDefault();

  if (!validateForm()) {
    return;
  }

  const formData = new FormData();
  formData.append("resume", resumeInput.files[0]);
  formData.append("job_description", jobDescriptionInput.value.trim());

  setLoading(true);
  clearMessages();
  hideElement(resultsSection);

  try {
    const response = await fetch("/analyze", {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (!response.ok) {
      showError(data.error || "Analysis failed. Please try again.");
      return;
    }

    displayResults(data);
  } catch (err) {
    showError("Network error. Make sure the server is running and try again.");
    console.error(err);
  } finally {
    setLoading(false);
  }
}

function handleReset() {
  form.reset();
  updateFileName(null);
  clearMessages();
  hideElement(resultsSection);
  hideElement(loadingSection);
  setLoading(false);
}

dropzone.addEventListener("click", () => resumeInput.click());

dropzone.addEventListener("dragover", (event) => {
  event.preventDefault();
  dropzone.classList.add("dragover");
});

dropzone.addEventListener("dragleave", () => {
  dropzone.classList.remove("dragover");
});

dropzone.addEventListener("drop", (event) => {
  event.preventDefault();
  dropzone.classList.remove("dragover");

  const file = event.dataTransfer.files[0];
  if (!file) return;

  if (!isValidFile(file)) {
    showError("Invalid file type. Only PDF and DOCX files are allowed.");
    return;
  }

  const dataTransfer = new DataTransfer();
  dataTransfer.items.add(file);
  resumeInput.files = dataTransfer.files;
  updateFileName(file);
  clearMessages();
});

resumeInput.addEventListener("change", () => {
  const file = resumeInput.files[0];
  if (file && !isValidFile(file)) {
    showError("Invalid file type. Only PDF and DOCX files are allowed.");
    resumeInput.value = "";
    updateFileName(null);
    return;
  }
  updateFileName(file);
  clearMessages();
});

form.addEventListener("submit", handleSubmit);
resetBtn.addEventListener("click", handleReset);
