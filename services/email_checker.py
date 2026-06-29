"""Email domain analysis for job scam detection."""

import re
from typing import Dict, List

from utils.helpers import extract_domain, normalize_company_name

FREE_EMAIL_DOMAINS = {
  'gmail.com',
  'yahoo.com',
  'yahoo.co.uk',
  'outlook.com',
  'hotmail.com',
  'live.com',
  'aol.com',
  'icloud.com',
  'protonmail.com',
  'mail.com',
  'yandex.com',
  'rediffmail.com',
  'zoho.com',
}


def analyze_email(email: str, company_name: str = '') -> Dict:
  """
  Analyze email address for scam indicators.
  Returns flags and human-readable reasons.
  """
  reasons: List[str] = []
  flags: Dict[str, bool] = {
    'free_email': False,
    'company_mismatch': False,
    'suspicious_format': False,
    'missing_email': False,
  }

  if not email or not email.strip():
    flags['missing_email'] = True
    reasons.append('No recruiter email provided')
    return {'flags': flags, 'reasons': reasons, 'score': 0.3}

  email = email.strip().lower()
  domain = extract_domain(email)

  if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
    flags['suspicious_format'] = True
    reasons.append('Email format appears invalid or suspicious')

  if domain in FREE_EMAIL_DOMAINS:
    flags['free_email'] = True
    reasons.append(f'Free email provider detected ({domain}) instead of company domain')

  if company_name:
    company_norm = normalize_company_name(company_name)
    domain_base = domain.split('.')[0] if domain else ''

    if company_norm and domain_base:
      if len(company_norm) >= 3 and company_norm not in domain_base and domain_base not in company_norm:
        if domain in FREE_EMAIL_DOMAINS or not any(
          part in domain for part in company_norm.split() if len(part) > 3
        ):
          flags['company_mismatch'] = True
          reasons.append('Email domain does not match the stated company name')

  score = 0.0
  if flags['free_email']:
    score += 0.35
  if flags['company_mismatch']:
    score += 0.25
  if flags['suspicious_format']:
    score += 0.2
  if flags['missing_email']:
    score += 0.15

  return {'flags': flags, 'reasons': reasons, 'score': min(score, 1.0)}
