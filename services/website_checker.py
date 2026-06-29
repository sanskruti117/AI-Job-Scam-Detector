"""Website URL analysis for job scam detection."""

import re
from typing import Dict, List
from urllib.parse import urlparse

SUSPICIOUS_TLDS = {'.xyz', '.top', '.click', '.biz', '.tk', '.ml', '.ga', '.cf', '.gq', '.work', '.info'}


def _normalize_url(url: str) -> str:
  """Ensure URL has a scheme for parsing."""
  url = url.strip()
  if not url:
    return ''
  if not url.startswith(('http://', 'https://')):
    url = 'http://' + url
  return url


def analyze_website(website: str, company_name: str = '') -> Dict:
  """
  Analyze website URL for scam indicators.
  Returns flags and human-readable reasons.
  """
  reasons: List[str] = []
  flags: Dict[str, bool] = {
    'no_https': False,
    'suspicious_tld': False,
    'long_url': False,
    'missing_website': False,
    'suspicious_chars': False,
  }

  if not website or not website.strip():
    flags['missing_website'] = True
    reasons.append('No company website provided')
    return {'flags': flags, 'reasons': reasons, 'score': 0.15}

  normalized = _normalize_url(website)
  parsed = urlparse(normalized)
  hostname = (parsed.hostname or '').lower()
  full_url = normalized.lower()

  if not parsed.scheme.startswith('https'):
    flags['no_https'] = True
    reasons.append('Website does not use HTTPS (insecure connection)')

  for tld in SUSPICIOUS_TLDS:
    if hostname.endswith(tld) or tld in full_url:
      flags['suspicious_tld'] = True
      reasons.append(f'Suspicious website extension detected ({tld})')
      break

  if len(full_url) > 80:
    flags['long_url'] = True
    reasons.append('Unusually long or complex website URL')

  if re.search(r'[@%]|[^\w\-.:/]', hostname):
    flags['suspicious_chars'] = True
    reasons.append('Website URL contains suspicious characters')

  score = 0.0
  if flags['suspicious_tld']:
    score += 0.4
  if flags['no_https']:
    score += 0.2
  if flags['long_url']:
    score += 0.15
  if flags['suspicious_chars']:
    score += 0.2

  return {'flags': flags, 'reasons': reasons, 'score': min(score, 1.0)}
