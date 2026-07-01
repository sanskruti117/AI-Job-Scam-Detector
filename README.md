# AI-Powered Fake Internship & Job Detection System

An intelligent web application that helps students and job seekers identify fraudulent internship and job postings using Machine Learning, Natural Language Processing, and rule-based analysis.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![Scikit-learn](https://img.shields.io/badge/Scikit-learn-1.5-orange)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-purple)

## Project Overview

Students frequently receive fake internship and job offers through LinkedIn, WhatsApp, Telegram, Email, and other platforms. These scams often demand registration fees, personal information, or upfront payments.

This system analyzes job postings and predicts whether they are **REAL** or **SCAM** with:

- Confidence percentage
- Detailed explainable reasons
- Actionable recommendations
- Prediction history with export options

## Features

### Machine Learning
- TF-IDF text vectorization on combined job text fields
- Random Forest classifier trained on 17,000+ job postings
- Balanced class weights for fraud detection

### Handcrafted Feature Analysis
- **Email Analysis** — Detects Gmail, Yahoo, Outlook vs company domains
- **Website Analysis** — HTTPS check, suspicious TLDs (.xyz, .top, .click, .biz)
- **Salary Analysis** — Unrealistic compensation detection
- **Keyword Analysis** — Registration fees, urgency language, scam phrases
- **Grammar Analysis** — Capitalization, punctuation, text quality
- **Company Analysis** — Generic names, missing company info

### Explainable AI
- Human-readable risk indicators
- Positive legitimacy signals
- Personalized recommendations

### Bonus Features
- Confidence meter with animated progress bar
- Recent prediction history table
- Download individual results as PDF
- Export full history to CSV
- Dark mode toggle
- Loading animations and typing effect

## Installation

### Prerequisites
- Python 3.12+
- pip
- **Tesseract OCR** (for file upload/OCR feature)

### System Dependencies

**Tesseract OCR** is required for the OCR screenshot/PDF upload feature:

#### Windows
1. Download the installer from: https://github.com/UB-Mannheim/tesseract/wiki
2. Run `tesseract-ocr-w64-setup-v5.x.x.exe` (or latest version)
3. Use default installation path: `C:\Program Files\Tesseract-OCR`
4. The app will automatically detect and use it

#### macOS
```bash
brew install tesseract
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get install tesseract-ocr
```

### Setup

```bash
# Clone or navigate to the project
cd AI-Job-Scam-Detector

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Dataset

The project uses the **Fake Job Postings** dataset located at:

```
dataset/fake_job_postings.csv
```

| Column | Description |
|--------|-------------|
| `title` | Job title |
| `company_profile` | Company description |
| `description` | Job description |
| `requirements` | Job requirements |
| `benefits` | Benefits offered |
| `fraudulent` | Target label (0 = Real, 1 = Fake) |

The dataset contains approximately 17,800 job postings with binary fraud labels.

## How to Train

Train the ML model before running predictions:

```bash
python models/train_model.py
```

This will:
1. Load and preprocess the dataset
2. Fill missing values in text columns
3. Combine text features (title, company_profile, description, requirements, benefits)
4. Create TF-IDF vectors (5000 features, 1-2 gram)
5. Train a Random Forest classifier
6. Display evaluation metrics (Accuracy, Precision, Recall, F1, Confusion Matrix)
7. Save `models/model.pkl` and `models/vectorizer.pkl`

Expected output includes metrics like:
```
Accuracy:  ~0.97+
Precision: ~0.85+
Recall:    ~0.80+
F1 Score:  ~0.82+
```

## How to Run

```bash
# Train model first (if not already done)
python models/train_model.py

# Start the Flask application
python app.py
```

Open your browser and navigate to:

```
http://localhost:5000
```

### API Endpoint

```bash
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{
    "company_name": "Tech Corp",
    "job_title": "Data Entry Clerk",
    "email": "hr@gmail.com",
    "website": "http://techcorp.xyz",
    "salary": "$5000 per week",
    "location": "Remote",
    "description": "Work from home! No experience needed. Pay registration fee of $200. Apply now! Limited seats!"
  }'
```

## Project Structure

```
AI-Job-Scam-Detector/
├── app.py                  # Flask application & routes
├── config.py               # Configuration settings
├── requirements.txt        # Python dependencies
├── README.md
├── .gitignore
├── instance/
│   └── database.db         # SQLite prediction history
├── dataset/
│   └── fake_job_postings.csv
├── models/
│   ├── train_model.py      # Model training script
│   ├── predict.py          # Prediction & explainability
│   ├── model.pkl           # Trained model (after training)
│   └── vectorizer.pkl      # TF-IDF vectorizer
├── services/
│   ├── feature_extractor.py
│   ├── email_checker.py
│   ├── website_checker.py
│   ├── salary_checker.py
│   ├── keyword_checker.py
│   ├── grammar_checker.py
│   └── company_checker.py
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── result.html
│   ├── about.html
│   └── 404.html
├── static/
│   ├── css/style.css
│   ├── js/main.js
│   └── images/
└── utils/
    ├── helpers.py
    └── database.py
```

## Screenshots

> Placeholder: Add screenshots of the home page, analysis form, and result page here.

## Future Enhancements

- [ ] Real-time URL verification via web scraping
- [ ] LinkedIn company profile API integration
- [ ] Multi-language support for international scams
- [ ] Deep learning models (BERT, DistilBERT)
- [ ] User authentication and personal dashboards
- [ ] Email forwarding integration for automatic analysis
- [ ] Mobile app (React Native / Flutter)
- [ ] Community scam reporting database
- [ ] Admin panel for model retraining

## License

This project is for educational purposes.

## Developer

Fraud Detection Team — 2026
