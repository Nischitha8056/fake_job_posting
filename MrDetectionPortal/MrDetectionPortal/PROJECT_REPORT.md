# MrDetectionPortal Project Report

## Title

MrDetectionPortal: Fake Job Posting Detection Website

## Developed By

Mahankali Ranadheer

## Problem Statement

Fake job postings can mislead students and job seekers by asking for money, personal documents, or contact through unofficial channels. This project aims to detect whether a job posting looks real or fake using machine learning and natural language processing.

## Objective

To build a web-based system where users can enter job posting details and receive a fake-job risk score with possible red flags and trust signals.

## Dataset

The project uses the Kaggle Real / Fake Job Posting Prediction dataset. It contains job posting text fields and metadata, with the target column `fraudulent`.

## Methodology

1. Load the dataset.
2. Clean missing values.
3. Combine job title, company profile, description, requirements, benefits, and metadata into one text feature.
4. Convert text into numerical features using TF-IDF.
5. Train a Logistic Regression classifier with balanced class weights.
6. Save the trained model.
7. Use Flask to serve the model through a website.
8. Show prediction result, risk percentage, red flags, and trust signals.

## Technologies Used

- Python
- Flask
- HTML
- CSS
- JavaScript
- Pandas
- Scikit-learn
- Joblib

## Model

The trained model uses TF-IDF Vectorization and Logistic Regression. Balanced class weight is used because fake job postings are fewer than real postings.

## Website Modules

- Home page
- Job details input form
- Prediction result card
- Risk score display
- Red flag explanation
- Safety reminder

## Expected Output

The system predicts:

- Likely Real
- Fake / Fraud Risk

It also shows a percentage score and basic explanation.

## Future Enhancements

- Add user login
- Add batch CSV prediction
- Add admin dashboard
- Add model comparison charts
- Add SHAP-based explainability
- Deploy on Render, Railway, or PythonAnywhere

## Branding

Website Name: MrDetectionPortal  
Powered by Mahankali Ranadheer
