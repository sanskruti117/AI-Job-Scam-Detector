"""Entity extraction service using spaCy and pattern-based text analysis."""

import re
from typing import Dict, List

import spacy
from spacy.matcher import Matcher

from utils.helpers import clean_text

SKILLS = [
    'python', 'java', 'c++', 'c#', 'javascript', 'react', 'angular', 'vue',
    'node', 'django', 'flask', 'sql', 'postgresql', 'mysql', 'mongodb',
    'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'git', 'html', 'css',
    'machine learning', 'data science', 'data analysis', 'excel', 'power bi',
    'tableau', 'nlp', 'computer vision', 'r', 'scala', 'spark', 'pandas',
    'tensorflow', 'pytorch', 'linux', 'networking', 'salesforce', 'crm',
    'communication', 'marketing', 'project management', 'scrum', 'agile',
]

PHONE_PATTERN = re.compile(
    r'(?:\+\d{1,3}[\s-]*)?(?:\(\d{2,4}\)[\s-]*)?\d{3,4}[\s-]*\d{3,4}(?:[\s-]*\d{2,4})?'
)
EMAIL_PATTERN = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
WEBSITE_PATTERN = re.compile(
    r'(?:https?://)?(?:www\.)?[A-Za-z0-9.-]+\.[A-Za-z]{2,6}(?:/[A-Za-z0-9._%+\-/#&?=]*)?'
)
SALARY_PATTERN = re.compile(
    r'\$?\s?\d{1,3}(?:[\d,]{0,3})+(?:\.\d{1,2})?\s?(?:k|K|lakhs|lakh|lacs|lacs)?'  # numeric salary
    r'(?:\s?(?:per\s?(?:year|month|week|hour)|pa|p\.a\.|annum))?'
)


def _normalize_text(text: str) -> str:
    return clean_text(text or '').strip()


def _first_match(pattern: re.Pattern, text: str) -> str:
    match = pattern.search(text)
    return match.group(0).strip() if match else ''


def _extract_email(text: str) -> str:
    return _first_match(EMAIL_PATTERN, text)


def _extract_website(text: str) -> str:
    website = _first_match(WEBSITE_PATTERN, text)
    if website and not website.startswith(('http://', 'https://')):
        website = 'https://' + website
    return website


def _extract_phone(text: str) -> str:
    phone = _first_match(PHONE_PATTERN, text)
    if phone:
        phone = re.sub(r'\s+', ' ', phone)
    return phone


def _extract_salary(text: str) -> str:
    salary = _first_match(SALARY_PATTERN, text)
    return salary


def _extract_list(text: str, candidates: List[str]) -> List[str]:
    text_lower = text.lower()
    found = []
    for candidate in candidates:
        if candidate in text_lower and candidate not in found:
            found.append(candidate)
    return found[:12]


def _build_source_text(job_data: Dict) -> str:
    values = [
        job_data.get('description', ''),
        job_data.get('company_name', ''),
        job_data.get('job_title', ''),
        job_data.get('email', ''),
        job_data.get('website', ''),
        job_data.get('salary', ''),
        job_data.get('location', ''),
    ]
    return ' '.join(str(value) for value in values if value).strip()


def _create_matcher(nlp):
    matcher = Matcher(nlp.vocab)

    matcher.add(
        'COMPANY_NAME',
        [
            [
                {'LOWER': {'IN': ['company', 'organization', 'employer', 'startup', 'firm', 'agency', 'corporation']}},
                {'IS_PUNCT': True, 'OP': '?'},
                {'LOWER': {'IN': ['name', 'is', ':-']}, 'OP': '?'},
                {'IS_PUNCT': True, 'OP': '?'},
                {'IS_TITLE': True, 'OP': '+'},
            ]
        ],
    )

    matcher.add(
        'RECRUITER_NAME',
        [
            [
                {'LOWER': {'IN': ['recruiter', 'hr', 'hiring', 'manager', 'contact']}},
                {'IS_PUNCT': True, 'OP': '?'},
                {'LOWER': {'IN': ['name', ':-', 'is', 'by']}, 'OP': '?'},
                {'IS_PUNCT': True, 'OP': '?'},
                {'IS_TITLE': True, 'OP': '+'},
            ]
        ],
    )

    matcher.add(
        'JOB_TITLE',
        [
            [
                {'LOWER': {'IN': ['position', 'role', 'opening', 'vacancy', 'title']}},
                {'IS_PUNCT': True, 'OP': '?'},
                {'LOWER': {'IN': ['is', ':-', 'for', 'available', 'opening']}, 'OP': '?'},
                {'IS_PUNCT': True, 'OP': '?'},
                {'IS_TITLE': True, 'OP': '+'},
            ]
        ],
    )

    matcher.add(
        'LOCATION',
        [
            [
                {'LOWER': {'IN': ['location', 'based', 'city', 'office']}},
                {'LOWER': {'IN': ['is', ':-', 'in', 'at']}, 'OP': '?'},
                {'IS_PUNCT': True, 'OP': '?'},
                {'IS_TITLE': True, 'OP': '+'},
            ]
        ],
    )

    return matcher


def _extract_entity_from_matches(doc, matcher, label: str) -> str:
    matches = matcher(doc)
    for _, start, end in matches:
        if doc.vocab.strings[_] == label:
            span = doc[start:end]
            text = span.text.strip()
            return text
    return ''


def _extract_company_heuristic(text: str) -> str:
    """Extract company name using heuristics when pattern matcher fails."""
    lines = text.split('\n')
    
    # First pass: Look for explicit company patterns with suffixes
    company_suffixes = ['pvt. ltd', 'pvt ltd', 'ltd.', 'ltd', 'inc.', 'inc', 'corp.', 'corp', 
                        'company', 'solutions', 'group', 'systems', 'technologies']
    
    for line in lines:
        line_lower = line.lower()
        
        # Check for explicit "company:" or "company name:" labels
        if 'company:' in line_lower or 'company name:' in line_lower:
            if ':' in line:
                company = line.split(':')[-1].strip()
                if company and len(company) > 2:
                    return company
        
        # Look for company suffixes in the line
        for suffix in company_suffixes:
            if suffix in line_lower:
                # Find the position of the suffix
                suffix_idx = line_lower.index(suffix)
                # Extract text starting from word boundary before suffix
                pre_text = line[:suffix_idx].strip()
                # Get the last 2-3 capitalized words as company name
                words = pre_text.split()
                company_words = []
                for w in reversed(words):
                    if w and (w[0].isupper() or w in ['pvt', 'Pvt']):
                        company_words.insert(0, w)
                    elif company_words:  # Stop if we hit a non-capitalized word after starting
                        break
                
                if company_words:
                    # Include the suffix and any following suffix-related words (like Ltd after Pvt.)
                    suffix_part = line[suffix_idx:].split()[0]
                    # Check if there's a trailing dot or additional suffix word
                    remaining = line[suffix_idx + len(suffix_part):].strip()
                    if remaining and remaining[0] in '.':
                        # Include dot
                        suffix_part += remaining[0]
                        remaining = remaining[1:].strip()
                    if remaining and (remaining.startswith('ltd') or remaining.startswith('Ltd')):
                        suffix_part += ' ' + remaining.split()[0]
                    
                    company = ' '.join(company_words + [suffix_part])
                    if len(company) > 3:
                        return company
    
    return ''


def extract_entities(job_data: Dict) -> Dict[str, object]:
    """Extract structured entities from job text input."""
    source_text = _build_source_text(job_data)
    text = _normalize_text(source_text)
    nlp = spacy.blank('en')
    matcher = _create_matcher(nlp)
    doc = nlp(text)

    company_name = _extract_entity_from_matches(doc, matcher, 'COMPANY_NAME')
    # Use heuristic if matcher doesn't find company
    if not company_name:
        company_name = _extract_company_heuristic(text)
    
    recruiter_name = _extract_entity_from_matches(doc, matcher, 'RECRUITER_NAME')
    job_title = _extract_entity_from_matches(doc, matcher, 'JOB_TITLE')
    location = _extract_entity_from_matches(doc, matcher, 'LOCATION')

    email = _extract_email(text)
    website = _extract_website(text)
    salary = _extract_salary(text)
    phone = _extract_phone(text)
    skills = _extract_list(text, SKILLS)

    structured = {
        'company_name': company_name,
        'recruiter_name': recruiter_name,
        'email': email,
        'website': website,
        'salary': salary,
        'job_title': job_title,
        'skills': skills,
        'phone': phone,
        'location': location,
        'entities': {
            'company_name': company_name,
            'recruiter_name': recruiter_name,
            'job_title': job_title,
            'location': location,
            'email': email,
            'website': website,
            'salary': salary,
            'phone': phone,
            'skills': skills,
        },
        'source_text': text,
    }

    return structured
