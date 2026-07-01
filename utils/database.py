"""SQLite database operations for prediction history."""

import os
import sqlite3
from datetime import datetime
from typing import Any, Dict, List

from config import Config


def get_connection() -> sqlite3.Connection:
  """Create a database connection with row factory."""
  os.makedirs(os.path.dirname(Config.DATABASE_PATH), exist_ok=True)
  conn = sqlite3.connect(Config.DATABASE_PATH)
  conn.row_factory = sqlite3.Row
  return conn


def init_db() -> None:
  """Initialize the predictions table if it does not exist."""
  conn = get_connection()
  try:
    conn.execute(
      '''
      CREATE TABLE IF NOT EXISTS predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company TEXT NOT NULL,
        job_title TEXT NOT NULL,
        email TEXT,
        website TEXT,
        salary TEXT,
        location TEXT,
        prediction TEXT,
        confidence REAL,
        trust_score INTEGER,
        risk_level TEXT,
        detailed_explanation TEXT,
        recommendations TEXT,
        reasons TEXT,
        created_at TEXT NOT NULL
      )
      '''
    )
    conn.commit()
  finally:
    conn.close()


def save_prediction(
  company: str,
  job_title: str,
  prediction: str,
  confidence: float,
  trust_score: int = 0,
  risk_level: str = '',
  detailed_explanation: str = '',
  recommendations: str = '',
  email: str = '',
  website: str = '',
  salary: str = '',
  location: str = '',
  reasons: str = '',
) -> int:
  """Save a prediction record to the database."""
  print(f"[DATABASE] Saving company: '{company}'")
  print(f"[DATABASE] Saving job_title: '{job_title}'")
  conn = get_connection()
  try:
    cursor = conn.execute(
      '''
      INSERT INTO predictions
        (company, job_title, email, website, salary, location,
         prediction, confidence, trust_score, risk_level, detailed_explanation, recommendations, reasons, created_at)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
      ''',
      (
        company,
        job_title,
        email,
        website,
        salary,
        location,
        prediction,
        confidence,
        trust_score,
        risk_level,
        detailed_explanation,
        recommendations,
        reasons,
        datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
      ),
    )
    conn.commit()
    prediction_id = cursor.lastrowid
    print(f"[DATABASE] Saved prediction ID {prediction_id} with company: '{company}'")
    return prediction_id
  finally:
    conn.close()


def get_recent_predictions(limit: int = 10) -> List[Dict[str, Any]]:
  """Fetch recent prediction records."""
  conn = get_connection()
  try:
    rows = conn.execute(
      '''
      SELECT id, company, job_title, prediction, confidence, trust_score, risk_level, created_at
      FROM predictions
      ORDER BY id DESC
      LIMIT ?
      ''',
      (limit,),
    ).fetchall()
    return [dict(row) for row in rows]
  finally:
    conn.close()


def get_all_predictions() -> List[Dict[str, Any]]:
  """Fetch all prediction records for export."""
  conn = get_connection()
  try:
    rows = conn.execute(
      '''
      SELECT id, company, job_title, email, website, salary, location,
             prediction, confidence, trust_score, risk_level, reasons, created_at
      FROM predictions
      ORDER BY id DESC
      '''
    ).fetchall()
    return [dict(row) for row in rows]
  finally:
    conn.close()


def get_prediction_by_id(prediction_id: int) -> Dict[str, Any] | None:
  """Fetch a single prediction by ID."""
  conn = get_connection()
  try:
    row = conn.execute(
      'SELECT * FROM predictions WHERE id = ?',
      (prediction_id,),
    ).fetchone()
    return dict(row) if row else None
  finally:
    conn.close()
