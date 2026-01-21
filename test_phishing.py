"""
Test script for Phishing Analyzer Module
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.phishing_analyzer import PhishingAnalyzer, AnalysisHistory

def test_phishing_analyzer():
    print("=" * 60)
    print("🎣 PHISHING ANALYZER TEST")
    print("=" * 60)
    
    analyzer = PhishingAnalyzer()
    history = AnalysisHistory()
    
    # Test cases
    test_emails = [
        {
            "name": "Obvious Phishing",
            "text": "URGENT! Your Amazon account has been suspended. Click here immediately to verify your identity: http://amazoon-verify.com. This is urgent action required for your security!"
        },
        {
            "name": "Legitimate Email",
            "text": "Hello John, your monthly billing statement is ready. Please review your account details in the dashboard."
        },
        {
            "name": "Suspicious Email",
            "text": "Hi, we need you to confirm your password and credit card details for security update. Please reply with this information."
        },
        {
            "name": "Prize Scam",
            "text": "Congratulations! You won a FREE prize worth $1000! Click here now to claim your winner status: bit.ly/claim-prize"
        },
        {
            "name": "Tech Support Scam",
            "text": "Your computer has been infected! Unusual activity detected on your account. Click urgently: http://fix-your-pc.com"
        }
    ]
    
    print("\n📧 EMAIL ANALYSIS TESTS:")
    print("-" * 60)
    
    for i, email in enumerate(test_emails, 1):
        print(f"\n[Test {i}] {email['name']}")
        print(f"Text: {email['text'][:60]}...")
        
        result = analyzer.analyze_text(email['text'])
        history.add_entry(email['text'], result, 'email')
        
        print(f"  Score: {result['score']}/100")
        print(f"  Level: {result['level']}")
        print(f"  Confidence: {result['confidence']}%")
        if result['issues']:
            print(f"  Issues: {len(result['issues'])} found")
            for issue in result['issues'][:3]:
                print(f"    - {issue}")
    
    # Test URLs
    print("\n\n🔗 URL ANALYSIS TESTS:")
    print("-" * 60)
    
    test_urls = [
        {
            "name": "Safe URL",
            "url": "https://github.com/official-repo"
        },
        {
            "name": "Suspicious URL (HTTP)",
            "url": "http://unsecure-bank.com/login"
        },
        {
            "name": "Shortened URL",
            "url": "https://bit.ly/claim-prize-xyz"
        },
        {
            "name": "IP Address",
            "url": "http://192.168.1.1/admin"
        },
        {
            "name": "Phishing Domain",
            "url": "https://paypa1.com/verify"
        }
    ]
    
    for i, url_test in enumerate(test_urls, 1):
        print(f"\n[Test {i}] {url_test['name']}")
        print(f"URL: {url_test['url']}")
        
        result = analyzer.analyze_url(url_test['url'])
        print(f"  Score: {result['score']}/50")
        if result['issues']:
            for issue in result['issues']:
                print(f"  - {issue}")
    
    # Test sender analysis
    print("\n\n👤 SENDER EMAIL ANALYSIS TESTS:")
    print("-" * 60)
    
    test_senders = [
        "noreply@amazon.com",
        "john.doe@paypa1.com",
        "support@microsoft-update.com",
        "admin123456@domain.com"
    ]
    
    for i, sender in enumerate(test_senders, 1):
        print(f"\n[Test {i}] {sender}")
        result = analyzer.analyze_sender(sender)
        print(f"  Score: {result['score']}/30")
        if result['issues']:
            for issue in result['issues']:
                print(f"  - {issue}")
    
    # History Statistics
    print("\n\n📊 ANALYSIS HISTORY:")
    print("-" * 60)
    stats = history.get_stats()
    print(f"Total analyses: {stats['total']}")
    print(f"Dangerous: {stats['dangerous']}")
    print(f"Suspicious: {stats['suspicious']}")
    print(f"Safe: {stats['safe']}")
    print(f"Average score: {stats['avg_score']:.1f}")
    
    print("\n" + "=" * 60)
    print("✅ TESTS COMPLETED SUCCESSFULLY!")
    print("=" * 60)

if __name__ == "__main__":
    test_phishing_analyzer()
