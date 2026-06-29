"""Central feature extraction combining all analysis services."""

from typing import Dict, List

from services.company_checker import analyze_company
from services.email_checker import analyze_email
from services.grammar_checker import analyze_grammar
from services.keyword_checker import analyze_keywords
from services.salary_checker import analyze_salary
from services.website_checker import analyze_website
from utils.helpers import clean_text, combine_text_fields


def extract_all_features(job_data: Dict) -> Dict:
  """
  Extract handcrafted features from job posting data.
  Returns combined analysis with scores, flags, and reasons.
  """
  company = clean_text(job_data.get('company_name', ''))
  title = clean_text(job_data.get('job_title', ''))
  email = clean_text(job_data.get('email', ''))
  website = clean_text(job_data.get('website', ''))
  salary = clean_text(job_data.get('salary', ''))
  location = clean_text(job_data.get('location', ''))
  description = clean_text(job_data.get('description', ''))

  combined_text = combine_text_fields(
    {
      'title': title,
      'company': company,
      'description': description,
      'location': location,
      'salary': salary,
    },
    ['title', 'company', 'description', 'location', 'salary'],
  )

  email_result = analyze_email(email, company)
  website_result = analyze_website(website, company)
  salary_result = analyze_salary(salary, title)
  keyword_result = analyze_keywords(combined_text)
  grammar_result = analyze_grammar(combined_text)
  company_result = analyze_company(company, combined_text)

  all_reasons: List[str] = []
  for result in [
    email_result, website_result, salary_result,
    keyword_result, grammar_result, company_result,
  ]:
    all_reasons.extend(result.get('reasons', []))

  heuristic_score = (
    email_result['score'] * 0.25
    + website_result['score'] * 0.15
    + salary_result['score'] * 0.15
    + keyword_result['score'] * 0.25
    + grammar_result['score'] * 0.1
    + company_result['score'] * 0.1
  )

  return {
    'combined_text': combined_text,
    'heuristic_score': min(heuristic_score, 1.0),
    'reasons': all_reasons,
    'email': email_result,
    'website': website_result,
    'salary': salary_result,
    'keywords': keyword_result,
    'grammar': grammar_result,
    'company': company_result,
  }


def build_ml_text(job_data: Dict) -> str:
  """Build combined text for ML model input (matches training format)."""
  return combine_text_fields(
    {
      'title': job_data.get('job_title', ''),
      'company_profile': job_data.get('company_name', ''),
      'description': job_data.get('description', ''),
      'requirements': '',
      'benefits': job_data.get('salary', ''),
    },
    ['title', 'company_profile', 'description', 'requirements', 'benefits'],
  )
