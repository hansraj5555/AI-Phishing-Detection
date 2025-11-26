"""
Feature Extraction Module for Phishing Detection
Extracts 35+ features from URLs for ML training
"""

import re
import math
import socket
import ssl
import warnings
import whois
import tldextract
import validators
from urllib.parse import urlparse, parse_qs
from datetime import datetime
from collections import Counter
import dns.resolver
import requests
from bs4 import BeautifulSoup
import logging
from typing import Dict, Optional

# Suppress warnings from whois library
warnings.filterwarnings('ignore')
logging.getLogger('whois').setLevel(logging.ERROR)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class URLFeatureExtractor:
    """Extracts comprehensive features from URLs"""
    
    def __init__(self, enable_network_features=False):
        """
        Args:
            enable_network_features: If False, skips slow WHOIS/DNS/SSL checks
        """
        self.enable_network_features = enable_network_features
        
        # Suspicious keywords
        self.suspicious_keywords = [
            'login', 'signin', 'account', 'update', 'verify', 'secure',
            'banking', 'confirm', 'password', 'credential', 'suspend',
            'restricted', 'verify', 'validation', 'webscr', 'ebayisapi',
            'paypal', 'alert', 'urgent', 'important'
        ]
        
        # URL shorteners
        self.shorteners = [
            'bit.ly', 'goo.gl', 'tinyurl.com', 'ow.ly', 't.co',
            'is.gd', 'buff.ly', 'adf.ly', 'bit.do', 'mcaf.ee'
        ]
        
        # Trusted TLDs
        self.trusted_tlds = [
            'com', 'org', 'edu', 'gov', 'net', 'mil'
        ]
    
    def extract_all_features(self, url: str) -> Dict:
        """Extract all features from a URL"""
        features = {}
        
        try:
            # URL-based features (always fast)
            features.update(self._extract_url_features(url))
            
            # Domain-based features (slow if network enabled)
            features.update(self._extract_domain_features(url))
            
            # Lexical features (always fast)
            features.update(self._extract_lexical_features(url))
            
            # Content-based features (optional, always slow - disabled by default)
            # features.update(self._extract_content_features(url))
            
        except Exception as e:
            # Silently handle errors and return defaults
            for key in self._get_default_features():
                if key not in features:
                    features[key] = -1
        
        return features
    
    def _extract_url_features(self, url: str) -> Dict:
        """Extract URL-based features"""
        features = {}
        
        try:
            parsed = urlparse(url)
        except:
            # If URL parsing fails, return defaults
            return {f: -1 for f in [
                'url_length', 'has_https', 'has_ip', 'has_at_symbol', 'num_dots',
                'num_subdomains', 'is_shortened', 'has_suspicious_keyword', 
                'has_double_slash', 'has_prefix_suffix', 'num_hyphens', 
                'num_underscores', 'num_question_marks', 'num_ampersands', 
                'num_equals', 'domain_length', 'path_length', 'num_params', 
                'fragment_length', 'is_trusted_tld'
            ]}
        
        # 1. URL Length
        features['url_length'] = len(url)
        
        # 2. HTTPS presence
        features['has_https'] = 1 if parsed.scheme == 'https' else 0
        
        # 3. IP Address in URL (simple regex check, no DNS lookup)
        try:
            import ipaddress
            # Extract domain without port
            domain_part = parsed.netloc.split(':')[0]
            ipaddress.ip_address(domain_part)
            features['has_ip'] = 1
        except:
            features['has_ip'] = 0
        
        # 4. @ Symbol (obfuscation)
        features['has_at_symbol'] = 1 if '@' in url else 0
        
        # 5. Number of dots
        features['num_dots'] = url.count('.')
        
        # 6. Number of subdomains
        extracted = tldextract.extract(url)
        features['num_subdomains'] = len(extracted.subdomain.split('.')) if extracted.subdomain else 0
        
        # 7. URL Shortener
        features['is_shortened'] = 1 if any(short in parsed.netloc for short in self.shorteners) else 0
        
        # 8. Suspicious keywords
        features['has_suspicious_keyword'] = 1 if any(kw in url.lower() for kw in self.suspicious_keywords) else 0
        
        # 9. Double slash in path
        features['has_double_slash'] = 1 if '//' in parsed.path else 0
        
        # 10. Prefix/Suffix in domain (e.g., paypal-secure.com)
        features['has_prefix_suffix'] = 1 if '-' in parsed.netloc else 0
        
        # 11. Number of hyphens
        features['num_hyphens'] = url.count('-')
        
        # 12. Number of underscores
        features['num_underscores'] = url.count('_')
        
        # 13. Number of question marks
        features['num_question_marks'] = url.count('?')
        
        # 14. Number of ampersands
        features['num_ampersands'] = url.count('&')
        
        # 15. Number of equal signs
        features['num_equals'] = url.count('=')
        
        # 16. Domain length
        features['domain_length'] = len(parsed.netloc)
        
        # 17. Path length
        features['path_length'] = len(parsed.path)
        
        # 18. Number of parameters
        query_params = parse_qs(parsed.query)
        features['num_params'] = len(query_params)
        
        # 19. Fragment length
        features['fragment_length'] = len(parsed.fragment)
        
        # 20. TLD type
        tld = extracted.suffix
        features['is_trusted_tld'] = 1 if tld in self.trusted_tlds else 0
        
        return features
    
    def _extract_domain_features(self, url: str) -> Dict:
        """Extract domain-based features"""
        features = {}
        parsed = urlparse(url)
        domain = parsed.netloc
        
        # Skip network features if disabled (for speed)
        if not self.enable_network_features:
            features['domain_age_days'] = -1
            features['domain_age_months'] = -1
            features['domain_registration_length'] = -1
            features['has_dns_record'] = -1
            features['ssl_age_days'] = -1
            return features
        
        # 21. Domain age (with timeout)
        try:
            w = whois.whois(domain, timeout=2)  # Reduced timeout
            if w.creation_date:
                if isinstance(w.creation_date, list):
                    creation_date = w.creation_date[0]
                else:
                    creation_date = w.creation_date
                
                age_days = (datetime.now() - creation_date).days
                features['domain_age_days'] = age_days
                features['domain_age_months'] = age_days / 30
            else:
                features['domain_age_days'] = -1
                features['domain_age_months'] = -1
        except:
            features['domain_age_days'] = -1
            features['domain_age_months'] = -1
        
        # 22. Domain registration length
        try:
            if w.expiration_date:
                if isinstance(w.expiration_date, list):
                    expiration_date = w.expiration_date[0]
                else:
                    expiration_date = w.expiration_date
                
                if isinstance(creation_date, datetime):
                    reg_length = (expiration_date - creation_date).days
                    features['domain_registration_length'] = reg_length
                else:
                    features['domain_registration_length'] = -1
            else:
                features['domain_registration_length'] = -1
        except:
            features['domain_registration_length'] = -1
        
        # 23. DNS Records validity
        try:
            dns.resolver.resolve(domain, 'A', lifetime=2)  # 2 second timeout
            features['has_dns_record'] = 1
        except:
            features['has_dns_record'] = 0
        
        # 24. SSL Certificate age
        try:
            context = ssl.create_default_context()
            with socket.create_connection((domain, 443), timeout=2) as sock:  # 2 second timeout
                with context.wrap_socket(sock, server_hostname=domain) as ssock:
                    cert = ssock.getpeercert()
                    not_before = datetime.strptime(cert['notBefore'], '%b %d %H:%M:%S %Y %Z')
                    ssl_age_days = (datetime.now() - not_before).days
                    features['ssl_age_days'] = ssl_age_days
        except:
            features['ssl_age_days'] = -1
        
        return features
    
    def _extract_lexical_features(self, url: str) -> Dict:
        """Extract lexical features"""
        features = {}
        
        # 25. URL Entropy (randomness)
        features['url_entropy'] = self._calculate_entropy(url)
        
        # 26. Number of digits
        features['num_digits'] = sum(c.isdigit() for c in url)
        
        # 27. Number of letters
        features['num_letters'] = sum(c.isalpha() for c in url)
        
        # 28. Digit-letter ratio
        total_chars = features['num_digits'] + features['num_letters']
        features['digit_letter_ratio'] = features['num_digits'] / total_chars if total_chars > 0 else 0
        
        # 29. Uppercase to lowercase ratio
        num_upper = sum(c.isupper() for c in url)
        num_lower = sum(c.islower() for c in url)
        features['upper_lower_ratio'] = num_upper / num_lower if num_lower > 0 else 0
        
        # 30. Special character count
        features['num_special_chars'] = len(re.findall(r'[^a-zA-Z0-9]', url))
        
        # 31. Vowel to consonant ratio
        vowels = sum(1 for c in url.lower() if c in 'aeiou')
        consonants = sum(1 for c in url.lower() if c.isalpha() and c not in 'aeiou')
        features['vowel_consonant_ratio'] = vowels / consonants if consonants > 0 else 0
        
        # 32. Average word length
        words = re.findall(r'[a-zA-Z]+', url)
        avg_word_len = sum(len(w) for w in words) / len(words) if words else 0
        features['avg_word_length'] = avg_word_len
        
        # 33. Longest word length
        features['longest_word_length'] = max([len(w) for w in words]) if words else 0
        
        return features
    
    def _extract_content_features(self, url: str) -> Dict:
        """
        Extract content-based features (requires page fetch)
        WARNING: This is slow and may be blocked. Use sparingly.
        """
        features = {}
        
        try:
            response = requests.get(url, timeout=5, headers={'User-Agent': 'Mozilla/5.0'})
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 34. Number of external links
            links = soup.find_all('a', href=True)
            external_links = [l for l in links if not url in l['href']]
            features['num_external_links'] = len(external_links)
            
            # 35. Number of forms
            features['num_forms'] = len(soup.find_all('form'))
            
            # 36. Presence of iframes
            features['has_iframe'] = 1 if soup.find('iframe') else 0
            
            # 37. Favicon (legitimate sites usually have one)
            favicon = soup.find('link', rel='icon') or soup.find('link', rel='shortcut icon')
            features['has_favicon'] = 1 if favicon else 0
            
        except:
            features['num_external_links'] = -1
            features['num_forms'] = -1
            features['has_iframe'] = -1
            features['has_favicon'] = -1
        
        return features
    
    def _calculate_entropy(self, text: str) -> float:
        """Calculate Shannon entropy of a string"""
        if not text:
            return 0
        
        counts = Counter(text)
        total = len(text)
        entropy = -sum((count / total) * math.log2(count / total) for count in counts.values())
        
        return entropy
    
    def _get_default_features(self) -> Dict:
        """Return default feature dictionary"""
        return {
            'url_length': -1, 'has_https': -1, 'has_ip': -1, 'has_at_symbol': -1,
            'num_dots': -1, 'num_subdomains': -1, 'is_shortened': -1,
            'has_suspicious_keyword': -1, 'has_double_slash': -1,
            'has_prefix_suffix': -1, 'num_hyphens': -1, 'num_underscores': -1,
            'num_question_marks': -1, 'num_ampersands': -1, 'num_equals': -1,
            'domain_length': -1, 'path_length': -1, 'num_params': -1,
            'fragment_length': -1, 'is_trusted_tld': -1, 'domain_age_days': -1,
            'domain_age_months': -1, 'domain_registration_length': -1,
            'has_dns_record': -1, 'ssl_age_days': -1, 'url_entropy': -1,
            'num_digits': -1, 'num_letters': -1, 'digit_letter_ratio': -1,
            'upper_lower_ratio': -1, 'num_special_chars': -1,
            'vowel_consonant_ratio': -1, 'avg_word_length': -1,
            'longest_word_length': -1
        }


# Example usage
if __name__ == "__main__":
    extractor = URLFeatureExtractor()
    
    # Test URLs
    test_urls = [
        "https://www.google.com",
        "http://phishing-paypal-login.com/update",
        "http://125.67.89.12/secure/login.php"
    ]
    
    for url in test_urls:
        print(f"\n{'='*60}")
        print(f"URL: {url}")
        print('='*60)
        
        features = extractor.extract_all_features(url)
        
        for feature, value in features.items():
            print(f"{feature:30s}: {value}")