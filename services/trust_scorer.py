"""Trust score calculation combining multiple verification factors."""

from typing import Dict, List, Tuple


def _calculate_trust_score(features: Dict, ml_fraud_prob: float, company_info: Dict) -> Tuple[int, str, List[str]]:
    """
    Calculate trust score from 0-100 based on all verification factors.
    
    Returns:
        Tuple of (trust_score, risk_level, factors_affecting_score)
    """
    score = 50.0  # Start at neutral
    factors = []
    
    # === ML MODEL SCORE (Weight: 30%) ===
    # ML fraud probability: 0 = real, 1 = fraud
    ml_score = (1 - ml_fraud_prob) * 100  # Convert to trust (100 = real, 0 = fraud)
    ml_contribution = ml_score * 0.30
    score += ml_contribution - 15  # Adjust from neutral
    
    if ml_fraud_prob > 0.7:
        factors.append('ML model flagged as likely fraudulent')
    elif ml_fraud_prob < 0.3:
        factors.append('ML model flagged as likely legitimate')
    
    # === EMAIL VERIFICATION (Weight: 15%) ===
    email_flags = features.get('email', {}).get('flags', {})
    email_score = 50.0
    
    if not email_flags.get('missing_email'):
        email_score += 20
        if not email_flags.get('free_email'):
            email_score += 20
            factors.append('Professional company email domain detected')
        else:
            factors.append('Free email domain used (Gmail, Yahoo, Outlook)')
    else:
        factors.append('No email provided')
    
    score += email_score * 0.15 - 7.5
    
    # === WEBSITE VERIFICATION (Weight: 15%) ===
    website_flags = features.get('website', {}).get('flags', {})
    website_score = 50.0
    
    if not website_flags.get('missing_website'):
        website_score += 15
        if not website_flags.get('no_https'):
            website_score += 20
            factors.append('Secure HTTPS website provided')
        else:
            factors.append('Website lacks HTTPS security')
        if website_flags.get('suspicious_tld'):
            website_score -= 25
            factors.append('Suspicious domain extension detected (.xyz, .top, etc.)')
    else:
        factors.append('No website provided')
    
    score += website_score * 0.15 - 7.5
    
    # === SCAM KEYWORDS (Weight: 20%) ===
    keyword_flags = features.get('keywords', {}).get('flags', {})
    keyword_score = 100.0
    
    if keyword_flags.get('fee_detected'):
        keyword_score -= 30
        factors.append('Registration or payment fees mentioned')
    if keyword_flags.get('urgency_detected'):
        keyword_score -= 20
        factors.append('Aggressive urgency language detected')
    if keyword_flags.get('too_good_true'):
        keyword_score -= 25
        factors.append('Unrealistic benefits or promises')
    
    if keyword_score == 100.0:
        factors.append('No common scam keywords detected')
    
    score += keyword_score * 0.20 - 20
    
    # === SALARY ANALYSIS (Weight: 10%) ===
    salary_flags = features.get('salary', {}).get('flags', {})
    salary_score = 100.0
    
    if salary_flags.get('unrealistic_high'):
        salary_score -= 40
        factors.append('Unrealistically high salary for role')
    elif salary_flags.get('unrealistic_low'):
        salary_score -= 25
        factors.append('Unrealistically low salary for role')
    
    if not salary_flags.get('missing_salary'):
        if salary_score == 100.0:
            factors.append('Salary range appears realistic')
    else:
        factors.append('No salary information provided')
    
    score += salary_score * 0.10 - 10
    
    # === GRAMMAR & TEXT QUALITY (Weight: 5%) ===
    grammar_flags = features.get('grammar', {}).get('flags', {})
    grammar_score = 100.0
    
    if grammar_flags.get('poor_capitalization'):
        grammar_score -= 15
    if grammar_flags.get('excessive_punctuation'):
        grammar_score -= 15
    if grammar_flags.get('spelling_errors'):
        grammar_score -= 20
        factors.append('Multiple spelling or grammar errors detected')
    else:
        factors.append('Good grammar and text quality')
    
    score += grammar_score * 0.05 - 5
    
    # === COMPANY VERIFICATION (Weight: 5%) ===
    company_score = 50.0
    
    if company_info.get('website'):
        company_score += 25
        factors.append(f'Official company website found: {company_info["website"]}')
    if company_info.get('linkedin'):
        company_score += 15
        factors.append('LinkedIn company page verified')
    
    score += company_score * 0.05 - 2.5
    
    # Clamp score to 0-100
    trust_score = max(0, min(100, int(round(score))))
    
    # Determine risk level
    if trust_score >= 75:
        risk_level = 'LOW'
    elif trust_score >= 50:
        risk_level = 'MEDIUM'
    else:
        risk_level = 'HIGH'
    
    return trust_score, risk_level, factors


def get_recommendation(trust_score: int, risk_level: str, job_data: Dict) -> List[str]:
    """Generate actionable recommendations based on trust score."""
    recommendations = []
    
    if risk_level == 'HIGH':
        recommendations.extend([
            '⚠️ Avoid this opportunity. Strong fraud indicators detected.',
            'Do not share personal information, bank details, or documents.',
            'Never pay any money for application, interview, or training.',
            'Search for the company name + "scam" to verify reported issues.',
            'Report this posting to the platform where you found it.',
        ])
    elif risk_level == 'MEDIUM':
        recommendations.extend([
            '⚡ Exercise caution. Verify independently before proceeding.',
            'Verify the company on their official website and LinkedIn.',
            'Contact HR through official company channels to confirm the role.',
            'Check employee reviews on Glassdoor or similar platforms.',
            'Be skeptical of requests for fees or personal information.',
        ])
    else:  # LOW
        recommendations.extend([
            '✓ This opportunity appears legitimate based on our analysis.',
            'Still verify the company independently before sharing personal data.',
            'Confirm the recruiter through the company official careers page.',
            'Review the complete job description for clarity and professionalism.',
            'Trust your instincts—if something feels off, investigate further.',
        ])
    
    return recommendations
