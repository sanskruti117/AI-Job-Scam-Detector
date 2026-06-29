"""Salary analysis for unrealistic compensation detection."""

import re
from typing import Dict, List, Optional, Tuple


def _parse_salary_numbers(salary_text: str) -> Tuple[Optional[float], Optional[float]]:
  """Extract min and max salary values from text."""
  if not salary_text:
    return None, None

  text = salary_text.lower().replace(',', '')
  numbers = re.findall(r'\d+(?:\.\d+)?', text)

  if not numbers:
    return None, None

  values = [float(n) for n in numbers]

  # Handle k notation (e.g., 50k)
  if 'k' in text or 'thousand' in text:
    values = [v * 1000 if v < 1000 else v for v in values]

  if len(values) >= 2:
    return min(values), max(values)
  return values[0], values[0]


def analyze_salary(salary: str, job_title: str = '') -> Dict:
  """
  Analyze salary for unrealistic compensation indicators.
  Returns flags and human-readable reasons.
  """
  reasons: List[str] = []
  flags: Dict[str, bool] = {
    'unrealistic_high': False,
    'unrealistic_low': False,
    'vague_salary': False,
    'no_salary': False,
  }

  if not salary or not salary.strip():
    flags['no_salary'] = True
    return {'flags': flags, 'reasons': reasons, 'score': 0.05}

  salary_lower = salary.lower().strip()
  min_val, max_val = _parse_salary_numbers(salary_lower)

  vague_patterns = [
    'negotiable', 'competitive', 'attractive', 'based on experience',
    'depends', 'open', 'discuss', 'n/a', 'not specified',
  ]
  if any(p in salary_lower for p in vague_patterns) and min_val is None:
    flags['vague_salary'] = True
    reasons.append('Salary details are vague or unspecified')

  title_lower = job_title.lower() if job_title else ''
  is_intern = any(w in title_lower for w in ['intern', 'trainee', 'fresher', 'entry'])

  if max_val is not None:
    if is_intern and max_val > 150000:
      flags['unrealistic_high'] = True
      reasons.append('Unrealistic salary for an intern/entry-level position')
    elif not is_intern and max_val > 500000:
      flags['unrealistic_high'] = True
      reasons.append('Extremely high salary that may be bait for scams')
    elif max_val < 10000 and not is_intern and min_val is not None:
      flags['unrealistic_low'] = True
      reasons.append('Suspiciously low salary for a professional role')

  if min_val is not None and max_val is not None and max_val > min_val * 10:
    flags['unrealistic_high'] = True
    reasons.append('Unrealistic salary range spread detected')

  score = 0.0
  if flags['unrealistic_high']:
    score += 0.35
  if flags['unrealistic_low']:
    score += 0.2
  if flags['vague_salary']:
    score += 0.1

  return {'flags': flags, 'reasons': reasons, 'score': min(score, 1.0)}
