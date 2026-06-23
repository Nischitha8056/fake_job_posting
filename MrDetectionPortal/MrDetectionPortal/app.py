from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model" / "fake_job_model.joblib"

TEXT_COLUMNS = [
    "title",
    "location",
    "department",
    "salary_range",
    "company_profile",
    "description",
    "requirements",
    "benefits",
    "employment_type",
    "required_experience",
    "required_education",
    "industry",
    "function",
]
BINARY_COLUMNS = ["telecommuting", "has_company_logo", "has_questions"]

app = Flask(__name__)
model_bundle: dict[str, Any] | None = None


def load_model() -> dict[str, Any] | None:
    if MODEL_PATH.exists():
        return joblib.load(MODEL_PATH)
    return None


def text_from_payload(payload: dict[str, Any]) -> str:
    chunks: list[str] = []
    for column in TEXT_COLUMNS:
        chunks.append(str(payload.get(column, "") or ""))

    telecommuting = int(payload.get("telecommuting", 0) or 0)
    has_company_logo = int(payload.get("has_company_logo", 0) or 0)
    has_questions = int(payload.get("has_questions", 0) or 0)

    chunks.extend(
        [
            f"telecommuting_{telecommuting}",
            f"has_company_logo_{has_company_logo}",
            f"has_questions_{has_questions}",
        ]
    )
    return " ".join(chunks).strip()


def explain_payload(payload: dict[str, Any]) -> dict[str, list[str]]:
    joined_text = " ".join(str(payload.get(col, "") or "") for col in TEXT_COLUMNS).lower()
    red_flags: list[str] = []
    green_flags: list[str] = []

    suspicious_words = {
        "payment": "Mentions payment or money movement.",
        "processing fee": "Mentions a processing fee.",
        "registration fee": "Mentions a registration fee.",
        "wire transfer": "Mentions wire transfer.",
        "urgent": "Uses urgent language.",
        "quick money": "Promises quick money.",
        "no experience": "Says no experience is needed.",
        "work from home": "Highlights work-from-home heavily.",
        "gmail.com": "Uses a free Gmail contact instead of company mail.",
        "yahoo.com": "Uses a free Yahoo contact instead of company mail.",
        "whatsapp": "Asks to continue through WhatsApp.",
    }

    for word, reason in suspicious_words.items():
        if word in joined_text:
            red_flags.append(reason)

    if int(payload.get("has_company_logo", 0) or 0) == 0:
        red_flags.append("Company logo is missing.")
    else:
        green_flags.append("Company logo is present.")

    if int(payload.get("has_questions", 0) or 0) == 0:
        red_flags.append("No screening questions are included.")
    else:
        green_flags.append("Screening questions are included.")

    if len(str(payload.get("company_profile", "") or "")) > 80:
        green_flags.append("Company profile has some detail.")
    else:
        red_flags.append("Company profile is missing or too short.")

    if len(str(payload.get("requirements", "") or "")) > 80:
        green_flags.append("Requirements section is detailed.")
    else:
        red_flags.append("Requirements section is very short.")

    if not red_flags:
        red_flags.append("No strong red flags found from the visible text.")
    if not green_flags:
        green_flags.append("No strong trust signals found from the visible text.")

    return {"red_flags": red_flags[:6], "green_flags": green_flags[:6]}


def fallback_score(payload: dict[str, Any]) -> float:
    explanation = explain_payload(payload)
    red_count = len([x for x in explanation["red_flags"] if not x.startswith("No strong")])
    green_count = len([x for x in explanation["green_flags"] if not x.startswith("No strong")])

    score = 0.28 + red_count * 0.105 - green_count * 0.06
    text_len = len(text_from_payload(payload))
    if text_len < 150:
        score += 0.12
    if int(payload.get("has_company_logo", 0) or 0) == 0:
        score += 0.08
    if int(payload.get("has_questions", 0) or 0) == 0:
        score += 0.04

    return max(0.03, min(0.96, score))


@app.before_request
def ensure_model_loaded() -> None:
    global model_bundle
    if model_bundle is None:
        model_bundle = load_model()


@app.route("/")
def home():
    return render_template("index.html", model_ready=MODEL_PATH.exists())


@app.route("/health")
def health():
    return jsonify({"status": "ok", "model_ready": MODEL_PATH.exists()})


@app.route("/api/predict", methods=["POST"])
def predict():
    payload = request.get_json(silent=True) or {}
    if not isinstance(payload, dict):
        return jsonify({"error": "Invalid JSON payload"}), 400

    explanation = explain_payload(payload)
    used_model = "fallback_rules"

    if model_bundle and "pipeline" in model_bundle:
        pipeline = model_bundle["pipeline"]
        text = text_from_payload(payload)
        probability = float(pipeline.predict_proba([text])[0][1])
        used_model = "trained_ml_model"
    else:
        probability = fallback_score(payload)

    label = "Fake / Fraud Risk" if probability >= 0.5 else "Likely Real"
    risk_level = "High" if probability >= 0.7 else "Medium" if probability >= 0.4 else "Low"

    return jsonify(
        {
            "label": label,
            "risk_level": risk_level,
            "fake_probability": round(probability, 4),
            "fake_percentage": round(probability * 100, 2),
            "model_used": used_model,
            "red_flags": explanation["red_flags"],
            "green_flags": explanation["green_flags"],
            "note": "This tool is a screening assistant. Always verify the employer through official company channels before sharing personal details or money.",
        }
    )


if __name__ == "__main__":
    app.run(debug=True)
