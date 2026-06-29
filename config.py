"""Application configuration settings."""

import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
  """Base configuration for the Flask application."""

  SECRET_KEY = os.environ.get('SECRET_KEY', 'ai-job-scam-detector-secret-key-2026')
  DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'

  DATABASE_PATH = os.path.join(BASE_DIR, 'instance', 'database.db')

  DATASET_PATH = os.path.join(BASE_DIR, 'dataset', 'fake_job_postings.csv')
  MODEL_PATH = os.path.join(BASE_DIR, 'models', 'model.pkl')
  VECTORIZER_PATH = os.path.join(BASE_DIR, 'models', 'vectorizer.pkl')

  TEXT_COLUMNS = [
    'title',
    'company_profile',
    'description',
    'requirements',
    'benefits',
  ]

  TARGET_COLUMN = 'fraudulent'

  PROJECT_NAME = 'AI-Powered Fake Internship & Job Detection System'
  DEVELOPER_NAME = 'Fraud Detection Team'
  GITHUB_URL = 'https://github.com'
  CURRENT_YEAR = 2026
