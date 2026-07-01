"""ML prediction and explainable AI for job scam detection."""

import os
from typing import Dict, List, Tuple

import joblib
import numpy as np

from config import Config
from services.company_search import search_company
from services.entity_extractor import extract_entities
from services.feature_extractor import build_ml_text, extract_all_features
from services.trust_scorer import _calculate_trust_score, get_recommendation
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
    print(f"[PREDICT] Stage 1 - Extracted Company: '{entities.get('company_name')}'")
    print(f"[PREDICT] Stage 1 - Form Company: '{job_data.get('company_name')}'")
    
    # Populate missing job fields from extracted entities before prediction
    if not job_data.get('company_name') and entities.get('company_name'):
      job_data['company_name'] = entities['company_name']
      print(f"[PREDICT] Stage 1b - Populated job_data company: '{job_data['company_name']}'")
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
    except Exception:
      fraud_prob = 0.95

    # Calculate trust score from all verification factors
    trust_score, risk_level, trust_factors = _calculate_trust_score(
      features,
      fraud_prob,
      company_info,
    )
    
    # Get recommendations based on trust score
    recommendations = get_recommendation(trust_score, risk_level, job_data)

    return {
      'trust_score': trust_score,
      'risk_level': risk_level,
      'detailed_explanation': trust_factors,
      'recommendations': recommendations,
      'job_data': job_data,
      'entities': entities,
      'company_info': company_info,
      'ml_fraud_probability': round(fraud_prob * 100, 1),
    }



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
