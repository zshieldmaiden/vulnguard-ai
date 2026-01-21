"""
Comprehensive tests for phishing analyzer module
"""
import pytest
from src.phishing_analyzer import PhishingAnalyzer, AnalysisHistory


class TestPhishingAnalyzer:
    """Test suite for PhishingAnalyzer"""
    
    @pytest.fixture
    def analyzer(self):
        """Create analyzer instance for tests"""
        return PhishingAnalyzer()
    
    def test_analyze_text_safe(self, analyzer):
        """Test analysis of safe text"""
        result = analyzer.analyze_text("This is a regular message")
        assert isinstance(result, dict)
        assert 'score' in result
        assert 'level' in result
        assert result['score'] < 50
    
    def test_analyze_text_suspicious(self, analyzer):
        """Test analysis of suspicious text"""
        suspicious_text = "URGENT! Click here now to verify your account or it will be suspended!"
        result = analyzer.analyze_text(suspicious_text)
        assert result['score'] > 50
        assert '🚨' in result['level'] or '⚠️' in result['level']
    
    def test_analyze_text_empty(self, analyzer):
        """Test analysis of empty text"""
        result = analyzer.analyze_text("")
        assert result['score'] == 0
        assert result['level'] == '✅ Empty'
    
    def test_analyze_text_invalid_type(self, analyzer):
        """Test analysis with invalid input type"""
        with pytest.raises(ValueError):
            analyzer.analyze_text(123)
        
        with pytest.raises(ValueError):
            analyzer.analyze_text(None)
    
    def test_analyze_url_https(self, analyzer):
        """Test URL analysis for HTTPS"""
        result = analyzer.analyze_url("https://secure.example.com")
        assert isinstance(result, dict)
        assert 'score' in result
        assert result['score'] < 20  # Should be relatively safe
    
    def test_analyze_url_http(self, analyzer):
        """Test URL analysis for HTTP (insecure)"""
        result = analyzer.analyze_url("http://example.com")
        assert result['score'] > 10
        assert any('HTTPS' in issue or 'insecure' in issue for issue in result['issues'])
    
    def test_analyze_url_ip_address(self, analyzer):
        """Test URL analysis with IP address"""
        result = analyzer.analyze_url("http://192.168.1.1/login")
        assert result['score'] > 15
        assert any('IP address' in issue for issue in result['issues'])
    
    def test_analyze_url_shortener(self, analyzer):
        """Test URL analysis with shortened URL"""
        result = analyzer.analyze_url("https://bit.ly/abc123")
        assert result['score'] > 10
        assert any('shortener' in issue.lower() or 'shortened' in issue.lower() 
                   for issue in result['issues'])
    
    def test_analyze_url_invalid(self, analyzer):
        """Test URL analysis with invalid URL"""
        with pytest.raises(ValueError):
            analyzer.analyze_url("")
        
        with pytest.raises(ValueError):
            analyzer.analyze_url(None)
    
    def test_analyze_sender_legitimate(self, analyzer):
        """Test sender analysis for legitimate email"""
        result = analyzer.analyze_sender("user@gmail.com")
        assert result['score'] < 30
    
    def test_analyze_sender_suspicious(self, analyzer):
        """Test sender analysis for suspicious email"""
        result = analyzer.analyze_sender("admin@gmai1.com")  # Similar to gmail
        assert result['score'] >= 15
    
    def test_analyze_sender_invalid(self, analyzer):
        """Test sender analysis with invalid email"""
        with pytest.raises(ValueError):
            analyzer.analyze_sender("")
        
        with pytest.raises(ValueError):
            analyzer.analyze_sender(123)
    
    def test_analyze_bulk_valid(self, analyzer):
        """Test bulk analysis with valid texts"""
        texts = ["Safe email", "URGENT verify account now!!!"]
        results = analyzer.analyze_bulk(texts)
        assert len(results) > 0
        assert all(isinstance(r, dict) for r in results)
    
    def test_analyze_bulk_invalid_type(self, analyzer):
        """Test bulk analysis with invalid type"""
        with pytest.raises(ValueError):
            analyzer.analyze_bulk("single string instead of list")


class TestAnalysisHistory:
    """Test suite for AnalysisHistory"""
    
    @pytest.fixture
    def history(self):
        """Create history instance for tests"""
        return AnalysisHistory()
    
    def test_add_entry(self, history):
        """Test adding entry to history"""
        result = {'score': 50, 'level': 'Suspicious', 'issues': []}
        history.add_entry("Test text", result, "email")
        assert len(history.get_history()) == 1
    
    def test_clear_history(self, history):
        """Test clearing history"""
        result = {'score': 30, 'level': 'Safe', 'issues': []}
        history.add_entry("Test", result, "email")
        assert len(history.get_history()) > 0
        history.clear_history()
        assert len(history.get_history()) == 0
    
    def test_get_stats(self, history):
        """Test getting statistics"""
        history.add_entry("Safe email", {'score': 20, 'level': 'Safe', 'issues': []}, "email")
        history.add_entry("Suspicious link", {'score': 60, 'level': 'Suspicious', 'issues': []}, "url")
        stats = history.get_stats()
        assert 'total' in stats
        assert stats['total'] >= 2
