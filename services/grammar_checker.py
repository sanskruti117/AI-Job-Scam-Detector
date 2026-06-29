"""Grammar and text quality analysis."""

import re
from typing import Dict, List


def analyze_grammar(text: str) -> Dict:
  """
  Analyze text for grammar and quality issues common in scam posts.
  Returns flags and human-readable reasons.
  """
  reasons: List[str] = []
  flags: Dict[str, bool] = {
    'poor_capitalization': False,
    'excessive_punctuation': False,
    'repeated_symbols': False,
    'poor_quality': False,
  }

  if not text or len(text.strip()) < 20:
    return {'flags': flags, 'reasons': reasons, 'score': 0.0}

  # Capitalization issues
  words = re.findall(r'\b[a-zA-Z]+\b', text)
  if words:
    all_caps = sum(1 for w in words if w.isupper() and len(w) > 2)
    all_lower = sum(1 for w in words if w.islower())
    caps_ratio = all_caps / len(words)
    if caps_ratio > 0.15:
      flags['poor_capitalization'] = True
      reasons.append('Poor capitalization patterns detected')

  # Excessive punctuation
  exclamation_count = text.count('!')
  question_count = text.count('?')
  if exclamation_count > 5 or question_count > 5:
    flags['excessive_punctuation'] = True
    reasons.append('Excessive punctuation (! or ?) detected')

  # Repeated symbols
  if re.search(r'([!?.])\1{2,}', text) or re.search(r'(.)\1{4,}', text):
    flags['repeated_symbols'] = True
    reasons.append('Repeated symbols or characters detected')

  # Common spelling/grammar patterns in scams
  scam_grammar = [
    r'\bwork from home\b.*\bno experience\b',
    r'\bearn\s+\$?\d+',
    r'\bcontact\s+(me|us)\s+(on|via)\s+whatsapp\b',
    r'\bselected\s+candidate\b',
    r'\bcongratulations\b.*\bselected\b',
  ]
  grammar_hits = sum(1 for p in scam_grammar if re.search(p, text, re.I))
  if grammar_hits >= 2:
    flags['poor_quality'] = True
    reasons.append('Multiple scam-style language patterns in job description')

  # Very short description for a job post
  if len(text.strip()) < 100:
    flags['poor_quality'] = True
    reasons.append('Job description is unusually short')

  score = 0.0
  if flags['poor_capitalization']:
    score += 0.15
  if flags['excessive_punctuation']:
    score += 0.15
  if flags['repeated_symbols']:
    score += 0.2
  if flags['poor_quality']:
    score += 0.25

  return {'flags': flags, 'reasons': reasons, 'score': min(score, 1.0)}
