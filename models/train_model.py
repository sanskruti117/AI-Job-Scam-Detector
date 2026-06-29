"""
Train Random Forest classifier on fake job postings dataset.
Run: python models/train_model.py
"""

import os
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
  accuracy_score,
  classification_report,
  confusion_matrix,
  f1_score,
  precision_score,
  recall_score,
)
from sklearn.model_selection import train_test_split

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, BASE_DIR)

from config import Config
from utils.helpers import clean_text


def load_and_preprocess(filepath: str) -> pd.DataFrame:
  """Load dataset and perform preprocessing."""
  print(f'Loading dataset from: {filepath}')
  df = pd.read_csv(filepath)
  print(f'Dataset shape: {df.shape}')
  print(f'Fraudulent distribution:\n{df[Config.TARGET_COLUMN].value_counts()}')

  for col in Config.TEXT_COLUMNS:
    if col in df.columns:
      df[col] = df[col].fillna('').astype(str).apply(clean_text)
    else:
      df[col] = ''

  df['combined_text'] = df[Config.TEXT_COLUMNS].agg(' '.join, axis=1)
  df['combined_text'] = df['combined_text'].apply(clean_text)

  # Fill numeric columns used as additional features
  numeric_cols = ['telecommuting', 'has_company_logo', 'has_questions']
  for col in numeric_cols:
    if col in df.columns:
      df[col] = df[col].fillna(0)

  df = df.dropna(subset=[Config.TARGET_COLUMN])
  print(f'After preprocessing: {df.shape[0]} rows')
  return df


def train_model(df: pd.DataFrame) -> tuple:
  """Train TF-IDF + Random Forest pipeline."""
  X_text = df['combined_text'].values
  y = df[Config.TARGET_COLUMN].astype(int).values

  print('\nCreating TF-IDF vectors...')
  vectorizer = TfidfVectorizer(
    max_features=5000,
    ngram_range=(1, 2),
    min_df=2,
    max_df=0.95,
    stop_words='english',
    sublinear_tf=True,
  )
  X_tfidf = vectorizer.fit_transform(X_text)

  # Add numeric features
  numeric_cols = ['telecommuting', 'has_company_logo', 'has_questions']
  available_numeric = [c for c in numeric_cols if c in df.columns]
  if available_numeric:
    X_numeric = df[available_numeric].values
    X = np.hstack([X_tfidf.toarray(), X_numeric])
    print(f'Added numeric features: {available_numeric}')
  else:
    X = X_tfidf.toarray()

  X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y,
  )
  print(f'Training set: {X_train.shape[0]} | Test set: {X_test.shape[0]}')

  print('\nTraining Random Forest classifier...')
  model = RandomForestClassifier(
    n_estimators=200,
    max_depth=30,
    min_samples_split=5,
    min_samples_leaf=2,
    class_weight='balanced',
    random_state=42,
    n_jobs=-1,
  )
  model.fit(X_train, y_train)

  y_pred = model.predict(X_test)

  accuracy = accuracy_score(y_test, y_pred)
  precision = precision_score(y_test, y_pred, zero_division=0)
  recall = recall_score(y_test, y_pred, zero_division=0)
  f1 = f1_score(y_test, y_pred, zero_division=0)
  cm = confusion_matrix(y_test, y_pred)

  print('\n' + '=' * 50)
  print('MODEL EVALUATION METRICS')
  print('=' * 50)
  print(f'Accuracy:  {accuracy:.4f} ({accuracy * 100:.2f}%)')
  print(f'Precision: {precision:.4f}')
  print(f'Recall:    {recall:.4f}')
  print(f'F1 Score:  {f1:.4f}')
  print('\nConfusion Matrix:')
  print(cm)
  print('\nClassification Report:')
  print(classification_report(y_test, y_pred, target_names=['Real', 'Fake']))

  return model, vectorizer, available_numeric


def save_artifacts(model, vectorizer, numeric_cols: list) -> None:
  """Save trained model and vectorizer."""
  os.makedirs(os.path.dirname(Config.MODEL_PATH), exist_ok=True)

  artifacts = {
    'model': model,
    'vectorizer': vectorizer,
    'numeric_cols': numeric_cols,
  }
  joblib.dump(artifacts, Config.MODEL_PATH)
  joblib.dump(vectorizer, Config.VECTORIZER_PATH)
  print(f'\nModel saved to: {Config.MODEL_PATH}')
  print(f'Vectorizer saved to: {Config.VECTORIZER_PATH}')


def main() -> None:
  """Main training pipeline."""
  if not os.path.exists(Config.DATASET_PATH):
    print(f'Error: Dataset not found at {Config.DATASET_PATH}')
    sys.exit(1)

  df = load_and_preprocess(Config.DATASET_PATH)
  model, vectorizer, numeric_cols = train_model(df)
  save_artifacts(model, vectorizer, numeric_cols)
  print('\nTraining completed successfully!')


if __name__ == '__main__':
  main()
