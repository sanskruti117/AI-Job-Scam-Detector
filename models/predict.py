"""ML prediction and explainable AI for job scam detection."""

import os
from typing import Dict, List, Tuple

import joblib
import numpy as np

from config import Config
from services.company_search import search_company
from services.entity_extractor import extract_entities
from services.feature_extractor import build_ml_text, extract_all_features
from utils.helpers import clean_text


class JobScamPredictor:
  """Load model artifacts and predict job posting legitimacy."""

  def __init__(self) -> None:
    self.model = None
    self.vectorizer = None
    self.numeric_cols: List[str] = []
    self._loaded = False

  def load(self) -> bool:
    """Load model and vectorizer from disk."""
    if not os.path.exists(Config.MODEL_PATH):
      return False

    artifacts = joblib.load(Config.MODEL_PATH)
    if isinstance(artifacts, dict):
      self.model = artifacts['model']
      self.vectorizer = artifacts['vectorizer']
      self.numeric_cols = artifacts.get('numeric_cols', [])
    else:
      self.model = artifacts
      self.vectorizer = joblib.load(Config.VECTORIZER_PATH)

    self._loaded = True
    return True

  def _build_features(self, text: str, job_data: Dict) -> np.ndarray:
    """Build feature matrix for prediction."""
    X_tfidf = self.vectorizer.transform([text])

    if self.numeric_cols:
      numeric_values = []
      for col in self.numeric_cols:
        if col == 'has_company_logo':
          numeric_values.append(1 if job_data.get('website') else 0)
        elif col == 'has_questions':
          numeric_values.append(0)
        elif col == 'telecommuting':
          loc = job_data.get('location', '').lower()
          numeric_values.append(1 if 'remote' in loc or 'home' in loc else 0)
        else:
          numeric_values.append(0)
      X_numeric = np.array(numeric_values).reshape(1, -1)
      return np.hstack([X_tfidf.toarray(), X_numeric])

    return X_tfidf.toarray()

  def predict(self, job_data: Dict) -> Dict:
    """
    Predict whether a job posting is real or fake.
    Returns prediction label, confidence, reasons, and recommendations.
    """
    if not self._loaded:
      if not self.load():
        raise FileNotFoundError(
          'Model not found. Please run models/train_model.py first.'
        )

    entities = extract_entities(job_data)
    # Populate missing job fields from extracted entities before prediction
    if not job_data.get('company_name') and entities.get('company_name'):
      job_data['company_name'] = entities['company_name']
    if not job_data.get('job_title') and entities.get('job_title'):
      job_data['job_title'] = entities['job_title']
    if not job_data.get('website') and entities.get('website'):
      job_data['website'] = entities['website']
    if not job_data.get('email') and entities.get('email'):
      job_data['email'] = entities['email']
    if not job_data.get('salary') and entities.get('salary'):
      job_data['salary'] = entities['salary']
    if not job_data.get('location') and entities.get('location'):
      job_data['location'] = entities['location']

    # Automatically search for company information if company name is available
    company_info = {}
    if job_data.get('company_name'):
      try:
        company_info = search_company(
          job_data['company_name'],
          job_data.get('website'),
        )
        # Enrich job_data with discovered company info
        if company_info.get('website') and not job_data.get('website'):
          job_data['website'] = company_info['website']
        if company_info.get('description') and not job_data.get('company_description'):
          job_data['company_description'] = company_info['description']
      except Exception:
        pass  # Silently fail if search fails; continue with prediction

    text = build_ml_text(job_data)
    features = extract_all_features(job_data)
    X = self._build_features(text, job_data)

    try:
      prediction = int(self.model.predict(X)[0])
      probabilities = self.model.predict_proba(X)[0]
      fraud_prob = float(probabilities[1]) if len(probabilities) > 1 else float(probabilities[0])
      real_prob = 1.0 - fraud_prob
    except Exception:
      prediction = 1
      fraud_prob = 0.95
      real_prob = 0.05

    if prediction == 1:
      label = 'SCAM'
      confidence = fraud_prob * 100
    else:
      label = 'REAL'
      confidence = real_prob * 100

    heuristic_score = features['heuristic_score']
    if prediction == 1:
      blended_confidence = min(
        confidence + heuristic_score * 15,
        99.0,
      )
    else:
      blended_confidence = min(
        confidence + (1 - heuristic_score) * 10,
        99.0,
      )

    reasons = self._build_reasons(features, prediction, label)
    recommendations = self._build_recommendations(label, features)
    positive_signals = self._build_positive_signals(features, prediction)

    return {
      'prediction': label,
      'confidence': round(blended_confidence, 1),
      'ml_confidence': round(confidence, 1),
      'fraud_probability': round(fraud_prob * 100, 1),
      'reasons': reasons,
      'positive_signals': positive_signals,
      'recommendations': recommendations,
      'heuristic_score': round(heuristic_score * 100, 1),
      'job_data': job_data,
      'entities': entities,
      'company_info': company_info,
    }

  def _build_reasons(self, features: Dict, prediction: int, label: str) -> List[str]:
    """Build human-readable explanation reasons."""
    reasons = list(features.get('reasons', []))

    if prediction == 1 and not reasons:
      reasons.append('ML model detected fraudulent patterns in job content')

    if label == 'REAL' and not reasons:
      reasons.append('No major scam indicators detected in the submission')

    # Deduplicate while preserving order
    seen = set()
    unique_reasons = []
    for r in reasons:
      if r not in seen:
        seen.add(r)
        unique_reasons.append(r)

    return unique_reasons[:8]

  def _build_positive_signals(self, features: Dict, prediction: int) -> List[str]:
    """Build positive legitimacy signals for real jobs."""
    if prediction == 1:
      return []

    signals = []
    email_flags = features['email']['flags']
    website_flags = features['website']['flags']

    if not email_flags.get('free_email') and not email_flags.get('missing_email'):
      signals.append('Professional company email domain detected')
    if not website_flags.get('no_https') and not website_flags.get('missing_website'):
      signals.append('Secure HTTPS website provided')
    if not features['keywords']['flags'].get('fee_detected'):
      signals.append('No payment or registration fee language found')
    if not features['keywords']['flags'].get('urgency_detected'):
      signals.append('No aggressive urgency language detected')
    if features['combined_text'] and len(features['combined_text']) > 200:
      signals.append('Detailed job description provided')

    return signals[:5]

  def _build_recommendations(self, label: str, features: Dict) -> List[str]:
    """Build actionable recommendations for the user."""
    if label == 'SCAM':
      recs = [
        'Avoid paying any money for job applications or training.',
        'Verify the company on their official website and LinkedIn page.',
        'Never share bank details, OTP, or personal documents upfront.',
        'Search for the company name + "scam" before proceeding.',
        'Report suspicious postings to the platform where you found them.',
      ]
      if features['keywords']['flags'].get('fee_detected'):
        recs.insert(0, 'Do not pay registration, processing, or exam fees.')
      return recs

    return [
      'Still verify the company independently before sharing personal data.',
      'Check employee reviews on Glassdoor or similar platforms.',
      'Confirm the recruiter via the company\'s official careers page.',
      'Be cautious even with legitimate-looking offers.',
    ]


_predictor_instance = None


def get_predictor() -> JobScamPredictor:
  """Get or create singleton predictor instance."""
  global _predictor_instance
  if _predictor_instance is None:
    _predictor_instance = JobScamPredictor()
    _predictor_instance.load()
  return _predictor_instance


def analyze_job(job_data: Dict) -> Dict:
  """Convenience function to analyze a job posting."""
  return get_predictor().predict(job_data)
