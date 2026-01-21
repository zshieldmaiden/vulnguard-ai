"""
Phishing Email & URL Analyzer Module
Detects phishing attempts with multiple analysis techniques
"""

import re
import logging
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional
import hashlib

# Configure logging
logger = logging.getLogger(__name__)


class PhishingAnalyzer:
    """
    Multi-technique phishing detection system
    """
    
    def __init__(self):
        self.suspicious_keywords = {
            'urgent': 15, 'verify': 12, 'suspended': 15, 'confirm': 10,
            'update': 10, 'action required': 20, 'click here': 12,
            'prize': 18, 'winner': 18, 'free': 8, 'claim': 15,
            'account': 8, 'security': 8, 'unusual activity': 12,
            'compromised': 15, 'unauthorized': 15, 're-enter': 10,
            'authentication': 8, 'credentials': 12, 'password': 10,
        }
        
        self.url_shorteners = [
            'bit.ly', 'tinyurl.com', 't.co', 'short.link',
            'ow.ly', 'buff.ly', 'is.gd', 'tiny.cc'
        ]
        
        self.common_phishing_domains = [
            'paypa1.com', 'paypa.com', 'amazonn.com', 'amazoon.com',
            'googl.com', 'micrsoft.com', 'appleid-verify.com'
        ]
        
        # Risk score thresholds
        self.SAFE_THRESHOLD = 25
        self.SUSPICIOUS_THRESHOLD = 50
        
    def analyze_text(self, text: str) -> Dict[str, Any]:
        """
        Analyze email body or URL for phishing indicators.
        
        Args:
            text: Text content to analyze
            
        Returns:
            dict with score, level, issues, and confidence
            
        Raises:
            ValueError: If text is not a string
        """
        if not isinstance(text, str):
            logger.error(f"Invalid input: text must be string, got {type(text)}")
            raise ValueError(f"Text must be string, got {type(text)}")
        
        score = 0
        issues = []
        
        if not text or not text.strip():
            return {
                'score': 0,
                'level': '✅ Empty',
                'color': 'green',
                'issues': [],
                'confidence': 0.0
            }
        
        text_lower = text.lower()
        
        # 1. Suspicious Keywords Analysis
        keyword_matches = {}
        for keyword, weight in self.suspicious_keywords.items():
            if keyword in text_lower:
                count = text_lower.count(keyword)
                keyword_score = weight * min(count, 3)  # Cap at 3 occurrences
                score += keyword_score
                keyword_matches[keyword] = count
                issues.append(f"Suspicious keyword '{keyword}' found ({count}x)")
        
        # 2. URL/Link Analysis
        urls = re.findall(r'https?://[^\s]+', text)
        if urls:
            for url in urls:
                url_analysis = self.analyze_url(url)
                score += url_analysis['score']
                issues.extend(url_analysis['issues'])
        
        # 3. Length Check (unusually long)
        if len(text) > 5000:
            score += 8
            issues.append(f"Unusually long message ({len(text)} chars)")
        
        # 4. Urgency Pattern (multiple urgent keywords)
        urgent_words = ['urgent', 'immediately', 'now', 'asap', 'quickly']
        urgent_count = sum(text_lower.count(w) for w in urgent_words)
        if urgent_count >= 2:
            score += 15
            issues.append(f"High urgency language ({urgent_count} instances)")
        
        # 5. Request for Personal Info
        if any(phrase in text_lower for phrase in ['send', 'provide', 'enter', 'submit'] + \
               ['credit card', 'social security', 'password', 'bank account', 'cvv']):
            score += 20
            issues.append("Requests sensitive personal information")
        
        # 6. Suspicious Formatting
        if text.count('!!!') >= 2 or text.count('???') >= 2:
            score += 10
            issues.append("Excessive punctuation (!!!, ???)")
        
        # 7. Grammar/Spelling (basic check)
        common_misspellings = {
            'recieve': 'receive', 'occured': 'occurred',
            'teh': 'the', 'acccount': 'account'
        }
        spelling_errors = sum(1 for error in common_misspellings if error in text_lower)
        if spelling_errors >= 2:
            score += 8
            issues.append(f"Multiple spelling errors detected ({spelling_errors})")
        
        # 8. Phishing-specific patterns
        if re.search(r'click.*link|verify.*account|confirm.*identity', text_lower):
            score += 12
            issues.append("Classic phishing call-to-action detected")
        
        # Normalize score to 0-100
        final_score = min(score, 100)
        
        # Determine level
        if final_score >= self.SUSPICIOUS_THRESHOLD:
            level = "🚨 Dangerous - Likely Phishing"
            color = "red"
            confidence = min(1.0, (final_score - self.SUSPICIOUS_THRESHOLD) / 50)
        elif final_score >= self.SAFE_THRESHOLD:
            level = "⚠️ Suspicious - Proceed with Caution"
            color = "orange"
            confidence = min(1.0, (final_score - self.SAFE_THRESHOLD) / 25)
        else:
            level = "✅ Looks Safe"
            color = "green"
            confidence = max(0, 1.0 - (final_score / self.SAFE_THRESHOLD))
        
        return {
            'score': final_score,
            'level': level,
            'color': color,
            'issues': issues,
            'confidence': round(confidence * 100, 1)
        }
    
    def analyze_url(self, url: str) -> Dict[str, Any]:
        """
        Analyze URL for phishing indicators.
        
        Args:
            url: URL to analyze
            
        Returns:
            dict with score and issues
            
        Raises:
            ValueError: If URL is invalid
        """
        if not isinstance(url, str) or not url.strip():
            logger.error(f"Invalid URL: {url}")
            raise ValueError(f"URL must be non-empty string, got {type(url)}")
        score = 0
        issues = []
        
        url_lower = url.lower()
        
        # 1. Protocol check
        if 'http://' in url and 'https://' not in url:
            score += 15
            issues.append("Not using HTTPS (insecure)")
        
        # 2. URL shortener check
        if any(shortener in url_lower for shortener in self.url_shorteners):
            score += 12
            issues.append("Shortened URL detected (masks real destination)")
        
        # 3. Suspicious domain check
        if any(domain in url_lower for domain in self.common_phishing_domains):
            score += 25
            issues.append("Known phishing domain detected")
        
        # 4. IP address instead of domain
        if re.search(r'http[s]?://\d+\.\d+\.\d+\.\d+', url):
            score += 20
            issues.append("URL uses IP address instead of domain")
        
        # 5. Excessive subdomains
        domain_part = url.split('://')[1].split('/')[0] if '://' in url else url
        if domain_part.count('.') > 3:
            score += 10
            issues.append(f"Excessive subdomains ({domain_part.count('.')} dots)")
        
        # 6. Homograph attack indicators (similar-looking characters)
        if re.search(r'[0O][0O]|[1Il]', domain_part):
            score += 8
            issues.append("Potential homograph attack (similar characters)")
        
        # 7. Very long URL
        if len(url) > 200:
            score += 8
            issues.append(f"Unusually long URL ({len(url)} chars)")
        
        # 8. Special characters in domain
        domain_chars = re.findall(r'[^a-zA-Z0-9.\-:]', domain_part)
        if domain_chars:
            score += 5
            issues.append(f"Suspicious characters in domain: {set(domain_chars)}")
        
        return {'score': min(score, 50), 'issues': issues}
    
    def analyze_sender(self, sender_email: str) -> Dict[str, Any]:
        """
        Analyze sender email address.
        
        Args:
            sender_email: Email address to analyze
            
        Returns:
            dict with score and issues
            
        Raises:
            ValueError: If email format is invalid
        """
        if not isinstance(sender_email, str) or not sender_email.strip():
            logger.error(f"Invalid sender email: {sender_email}")
            raise ValueError(f"Email must be non-empty string")
        
        score = 0
        issues = []
        
        if '@' not in sender_email:
            return {'score': 20, 'issues': ['Invalid email format']}
        
        local_part, domain = sender_email.split('@', 1)
        
        # 1. Check domain legitimacy
        legitimate_domains = [
            'gmail.com', 'outlook.com', 'yahoo.com', 'icloud.com',
            'protonmail.com', 'company.com'
        ]
        
        if domain.lower() not in legitimate_domains:
            score += 10
            issues.append(f"Uncommon email domain: {domain}")
        
        # 2. Check for spoofed domains
        if any(legit in domain.lower() for legit in legitimate_domains):
            if domain.lower() not in legitimate_domains:
                score += 20
                issues.append("Possible spoofed/similar domain")
        
        # 3. Local part analysis
        if local_part.lower() in ['noreply', 'donotreply', 'system', 'admin']:
            score += 5
            issues.append("Automated/system sender address")
        
        # 4. Excessive numbers in local part
        if sum(1 for c in local_part if c.isdigit()) > len(local_part) * 0.5:
            score += 8
            issues.append("Unusual number of digits in sender address")
        
        return {'score': min(score, 30), 'issues': issues}
    
    def analyze_bulk(self, texts: List[str]) -> List[Dict[str, Any]]:
        """
        Analyze multiple texts and return results.
        
        Args:
            texts: List of texts to analyze
            
        Returns:
            List of analysis results
            
        Raises:
            ValueError: If texts is not a list
        """
        if not isinstance(texts, list):
            raise ValueError(f"texts must be list, got {type(texts)}")
        
        results = []
        for i, text in enumerate(texts):
            try:
                result = self.analyze_text(text)
                results.append(result)
            except Exception as e:
                logger.warning(f"Failed to analyze text {i}: {e}")
                continue
            result = self.analyze_text(text)
            results.append(result)
        return results
    
    def get_risk_percentage(self, score: int) -> str:
        """Convert score to risk percentage"""
        return f"{min(100, int(score))}"


class AnalysisHistory:
    """
    Manages analysis history
    """
    
    def __init__(self):
        self.history = []
    
    def add_entry(self, text: str, result: Dict, category: str = 'email') -> None:
        """Add analysis entry to history"""
        entry = {
            'timestamp': datetime.now().isoformat(),
            'category': category,
            'text_preview': text[:100] + '...' if len(text) > 100 else text,
            'score': result['score'],
            'level': result['level'],
            'issues_count': len(result['issues'])
        }
        self.history.append(entry)
    
    def get_history(self) -> List[Dict]:
        """Return history (most recent first)"""
        return sorted(self.history, key=lambda x: x['timestamp'], reverse=True)
    
    def clear_history(self) -> None:
        """Clear all history"""
        self.history = []
    
    def get_stats(self) -> Dict:
        """Get statistics about analyzed items"""
        if not self.history:
            return {
                'total': 0,
                'dangerous': 0,
                'suspicious': 0,
                'safe': 0,
                'avg_score': 0
            }
        
        dangerous = sum(1 for e in self.history if '🚨' in e['level'])
        suspicious = sum(1 for e in self.history if '⚠️' in e['level'])
        safe = sum(1 for e in self.history if '✅' in e['level'])
        avg_score = sum(e['score'] for e in self.history) / len(self.history)
        
        return {
            'total': len(self.history),
            'dangerous': dangerous,
            'suspicious': suspicious,
            'safe': safe,
            'avg_score': round(avg_score, 1)
        }
