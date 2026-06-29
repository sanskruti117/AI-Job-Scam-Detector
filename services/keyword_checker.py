"""Keyword and phrase analysis for scam detection."""

import re
from typing import Dict, List

FEE_KEYWORDS = [
  'registration fee', 'processing fee', 'exam fee', 'training fee',
  'security deposit', 'advance payment', 'upfront payment', 'pay first',
  'send money', 'wire transfer', 'western union', 'money transfer',
  'registration charges', 'application fee', 'startup fee',
]

URGENCY_KEYWORDS = [
  'immediate joining', 'limited seats', 'only today', 'apply now',
  'hurry', 'act fast', 'urgent hiring', 'last chance', 'limited time',
  'offer expires', 'today only', 'hurry up', 'immediate start',
  'no experience required', 'work from home guaranteed',
]

SCAM_PHRASES = [
  'earn money fast', 'get rich', 'easy money', 'guaranteed income',
  'no interview', 'selected candidate', 'congratulations you have been',
  'pay to get hired', 'visa processing fee', 'laptop deposit',
  'whatsapp only', 'contact on whatsapp', 'telegram',
  'data entry job', 'form filling', 'envelope stuffing',
  'crypto investment', 'bitcoin trading', 'forex trading',
  'mlm', 'multi level marketing', 'pyramid scheme',
  'personal bank account', 'share your bank details',
  'otp', 'pin code', 'cvv',
]


def _find_matches(text: str, patterns: List[str]) -> List[str]:
  """Find which patterns appear in the text."""
  text_lower = text.lower()
  found = []
  for pattern in patterns:
    if pattern in text_lower:
      found.append(pattern)
  return found


def analyze_keywords(text: str) -> Dict:
  """
  Analyze text for scam-related keywords and phrases.
  Returns flags and human-readable reasons.
  """
  reasons: List[str] = []
  flags: Dict[str, bool] = {
    'fee_detected': False,
    'urgency_detected': False,
    'scam_phrases': False,
  }

  if not text or not text.strip():
    return {'flags': flags, 'reasons': reasons, 'score': 0.0}

  fee_matches = _find_matches(text, FEE_KEYWORDS)
  if fee_matches:
    flags['fee_detected'] = True
    reasons.append(f'Registration or payment fee language detected: "{fee_matches[0]}"')

  urgency_matches = _find_matches(text, URGENCY_KEYWORDS)
  if urgency_matches:
    flags['urgency_detected'] = True
    reasons.append(f'Urgency language detected: "{urgency_matches[0]}"')

  scam_matches = _find_matches(text, SCAM_PHRASES)
  if scam_matches:
    flags['scam_phrases'] = True
    reasons.append(f'Suspicious scam phrase detected: "{scam_matches[0]}"')

  # Detect excessive caps words (shouting)
  words = re.findall(r'\b[A-Z]{3,}\b', text)
  if len(words) > 5:
    reasons.append('Excessive capitalization detected (common in scam posts)')

  score = 0.0
  if flags['fee_detected']:
    score += 0.45
  if flags['urgency_detected']:
    score += 0.25
  if flags['scam_phrases']:
    score += 0.35

  return {'flags': flags, 'reasons': reasons, 'score': min(score, 1.0)}
