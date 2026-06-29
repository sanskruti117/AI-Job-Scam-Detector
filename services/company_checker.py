"""Company name and profile analysis."""

import re
from typing import Dict, List


GENERIC_COMPANY_NAMES = [
  'company', 'organization', 'firm', 'enterprise', 'corporation',
  'global solutions', 'international', 'consulting services',
  'hr solutions', 'recruitment agency', 'job consultancy',
]


def analyze_company(company_name: str, description: str = '') -> Dict:
  """
  Analyze company name and related text for scam indicators.
  Returns flags and human-readable reasons.
  """
  reasons: List[str] = []
  flags: Dict[str, bool] = {
    'generic_name': False,
    'missing_company': False,
    'suspicious_name': False,
  }

  if not company_name or not company_name.strip():
    flags['missing_company'] = True
    reasons.append('Company name not provided')
    return {'flags': flags, 'reasons': reasons, 'score': 0.2}

  name_lower = company_name.lower().strip()

  for generic in GENERIC_COMPANY_NAMES:
    if name_lower == generic or name_lower.startswith(generic + ' '):
      flags['generic_name'] = True
      reasons.append('Generic or vague company name detected')
      break

  if re.search(r'\d{4,}', company_name):
    flags['suspicious_name'] = True
    reasons.append('Company name contains suspicious numeric patterns')

  if len(company_name.strip()) < 3:
    flags['suspicious_name'] = True
    reasons.append('Company name is too short to be legitimate')

  # Check if company is mentioned in description
  if description and len(description) > 50:
    name_parts = [p for p in re.split(r'\W+', name_lower) if len(p) > 3]
    desc_lower = description.lower()
    if name_parts and not any(part in desc_lower for part in name_parts):
      reasons.append('Company name not referenced in job description')

  score = 0.0
  if flags['generic_name']:
    score += 0.2
  if flags['missing_company']:
    score += 0.2
  if flags['suspicious_name']:
    score += 0.25

  return {'flags': flags, 'reasons': reasons, 'score': min(score, 1.0)}
