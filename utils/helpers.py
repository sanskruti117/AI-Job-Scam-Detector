"""Utility helper functions."""

import re
from typing import Any, Dict, List, Optional


def clean_text(text: Optional[str]) -> str:
  """Normalize and clean text input."""
  if text is None or not isinstance(text, str):
    return ''
  text = re.sub(r'<[^>]+>', ' ', text)
  text = re.sub(r'&[a-z]+;', ' ', text)
  text = re.sub(r'\s+', ' ', text)
  return text.strip()


def combine_text_fields(fields: Dict[str, Any], keys: List[str]) -> str:
  """Merge multiple text fields into a single feature string."""
  parts = []
  for key in keys:
    value = fields.get(key, '')
    cleaned = clean_text(str(value) if value is not None else '')
    if cleaned:
      parts.append(cleaned)
  return ' '.join(parts)


def extract_domain(email: str) -> str:
  """Extract domain from an email address."""
  if not email or '@' not in email:
    return ''
  return email.split('@')[-1].lower().strip()


def normalize_company_name(name: str) -> str:
  """Normalize company name for comparison."""
  if not name:
    return ''
  name = name.lower().strip()
  name = re.sub(r'[^a-z0-9\s]', '', name)
  name = re.sub(r'\s+', '', name)
  return name


def safe_float(value: Any, default: float = 0.0) -> float:
  """Safely convert a value to float."""
  try:
    return float(value)
  except (TypeError, ValueError):
    return default


def truncate_text(text: str, max_length: int = 200) -> str:
  """Truncate text to a maximum length."""
  if len(text) <= max_length:
    return text
  return text[:max_length - 3] + '...'
