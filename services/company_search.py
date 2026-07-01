"""Automated company information search and verification."""

import re
from typing import Dict, Optional
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


def _normalize_url(url: str) -> str:
    """Normalize and clean a URL."""
    if not url:
        return ''
    url = url.strip().lower()
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    return url


def _is_linkedin_url(url: str) -> bool:
    """Check if URL is a LinkedIn profile or company page."""
    return 'linkedin.com' in url.lower()


def _is_official_domain(domain: str, company_name: str) -> bool:
    """Check if domain looks like official company domain."""
    company_lower = company_name.lower()
    domain_lower = domain.lower()
    
    # Remove www and common TLDs
    domain_clean = domain_lower.replace('www.', '').split('.')[0]
    company_clean = company_lower.replace(' ', '').replace('-', '')
    
    return company_clean in domain_clean or domain_clean in company_clean


def _extract_company_info_from_website(url: str) -> Dict[str, str]:
    """Extract company description and metadata from website."""
    info = {
        'website': url,
        'description': '',
        'industry': '',
    }
    
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        response = requests.get(url, timeout=5, headers=headers)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc and meta_desc.get('content'):
            info['description'] = meta_desc.get('content', '').strip()[:200]
        
        # Extract from og:description if available
        og_desc = soup.find('meta', attrs={'property': 'og:description'})
        if og_desc and og_desc.get('content'):
            info['description'] = og_desc.get('content', '').strip()[:200]
        
        # Try to find about/company section
        if not info['description']:
            about_section = soup.find(['section', 'div'], {'class': re.compile('about', re.I)})
            if about_section:
                text = about_section.get_text(strip=True)
                info['description'] = text[:200]
        
        return info
    except Exception:
        return info


def _search_google_for_company(query: str) -> Optional[str]:
    """Search Google for company website (fallback method)."""
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        search_url = f'https://www.google.com/search?q={query}+official+website'
        response = requests.get(search_url, timeout=5, headers=headers)
        response.raise_for_status()
        
        # Extract URLs from search results (basic regex)
        urls = re.findall(r'https?://[^\s<>"{}|\\^`\[\]]*', response.text)
        for url in urls:
            if 'google.com' not in url and 'youtube.com' not in url:
                return url
        return None
    except Exception:
        return None


def search_company(company_name: str, provided_website: Optional[str] = None) -> Dict:
    """
    Search for company information automatically.
    
    Returns:
        Dict with keys:
        - website: Official website URL
        - linkedin: LinkedIn company page URL
        - description: Company description
        - industry: Company industry/type
        - headquarters: Headquarters location (if found)
        - verification_score: Confidence score (0-100)
    """
    company_name = company_name.strip()
    if not company_name:
        return {
            'website': '',
            'linkedin': '',
            'description': '',
            'industry': '',
            'headquarters': '',
            'verification_score': 0,
        }
    
    result = {
        'website': '',
        'linkedin': '',
        'description': '',
        'industry': '',
        'headquarters': '',
        'verification_score': 0,
    }
    
    # Use provided website if given
    website = ''
    if provided_website:
        website = _normalize_url(provided_website)
        if website:
            result['website'] = website
            result['verification_score'] += 20
    
    # If no website provided, try to find official website
    if not website:
        search_query = f'{company_name} official website'
        found_url = _search_google_for_company(search_query)
        if found_url:
            website = _normalize_url(found_url)
            if website and _is_official_domain(urlparse(website).netloc, company_name):
                result['website'] = website
                result['verification_score'] += 15
    
    # Search for LinkedIn company page
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        search_query = f'{company_name} linkedin company'
        search_url = f'https://www.google.com/search?q={search_query}'
        response = requests.get(search_url, timeout=5, headers=headers)
        
        linkedin_urls = re.findall(r'https?://(?:www\.)?linkedin\.com/company/[^\s<>"{}|\\^`\[\]]*', response.text)
        if linkedin_urls:
            result['linkedin'] = linkedin_urls[0]
            result['verification_score'] += 25
    except Exception:
        pass
    
    # Extract info from website if we found one
    if result['website']:
        site_info = _extract_company_info_from_website(result['website'])
        result['description'] = site_info.get('description', '')
        if result['description']:
            result['verification_score'] += 15
    
    # Clean up verification score
    result['verification_score'] = min(result['verification_score'], 100)
    
    return result
