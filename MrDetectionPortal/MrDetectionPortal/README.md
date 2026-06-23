# MrDetectionPortal

**Fake Job Posting Detection Website**  
**Powered by Mahankali Ranadheer**

MrDetectionPortal is a mini-project website that detects whether a job posting looks real or fake/fraudulent. It uses the Kaggle **Real / Fake Job Posting Prediction** dataset and provides a clean web interface for prediction.

## Features

- Modern responsive website UI
- Fake-job risk percentage
- Real/Fake prediction label
- Red flags and trust signals
- Flask backend API
- ML training script using TF-IDF + Logistic Regression
- Works in fallback mode before training
- Footer branding: **Powered by Mahankali Ranadheer**

## Project Structure

```text
MrDetectionPortal/
├── app.py
├── train_model.py
├── requirements.txt
├── README.md
├── data/
│   └── README.md
├── model/
│   └── README.md
├── static/
│   ├── app.js
│   └── style.css
└── templates/
    └── index.html
```

## Dataset

Download the Kaggle dataset CSV file:

```text
fake_job_postings.csv
```

Place it here:

```text
data/fake_job_postings.csv
```

Expected important columns include:

```text
title, location, department, salary_range, company_profile, description,
requirements, benefits, telecommuting, has_company_logo, has_questions,
employment_type, required_experience, required_education, industry,
function, fraudulent
```

The target column is:

```text
fraudulent
```

- `0` = Real job posting
- `1` = Fake/fraudulent job posting

## How to Run

### 1. Create virtual environment

```bash
python -m venv venv
```

### 2. Activate virtual environment

Windows:

```bash
venv\Scripts\activate
```

Mac/Linux:

```bash
source venv/bin/activate
```

### 3. Install requirements

```bash
pip install -r requirements.txt
```

### 4. Run website before training

```bash
python app.py
```

Open this in browser:

```text
http://127.0.0.1:5000
```

Before training, the website runs using fallback rule-based detection.

### 5. Train ML model

After placing the Kaggle CSV in the `data` folder:

```bash
python train_model.py
```

This creates:

```text
model/fake_job_model.joblib
model/metrics.json
```

### 6. Run final ML website

```bash
python app.py
```

Now the website uses the trained ML model.

## Model Approach

The model combines text fields and metadata into one feature text. Then it uses:

- TF-IDF Vectorizer
- Logistic Regression
- Balanced class weight because fake jobs are much fewer than real jobs

## API Endpoint

```text
POST /api/predict
```

Example JSON:

```json
{
  "title": "Junior Python Developer",
  "company_profile": "Registered software company with structured hiring process.",
  "description": "Develop backend APIs and automation tools.",
  "requirements": "Python, SQL, Git, communication skills.",
  "benefits": "Health insurance and paid leaves.",
  "telecommuting": 0,
  "has_company_logo": 1,
  "has_questions": 1
}
```

## Project Note

This project is a screening assistant, not a final legal or HR decision tool. Users should always verify job offers through official company channels.

---

**Website Name:** MrDetectionPortal  
**Powered by Mahankali Ranadheer**
