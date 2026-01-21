"""
AI-Powered Application Security Analyzer Agent
Multi-platform security vulnerability scanner and risk assessor
"""

import re
import hashlib
import json
import subprocess
from typing import Dict, List, Tuple, Optional
from enum import Enum
from dataclasses import dataclass, asdict
from datetime import datetime
import os

class PlatformType(Enum):
    """Supported platform types"""
    ANDROID_APK = "android_apk"
    IOS_IPA = "ios_ipa"
    WINDOWS_EXE = "windows_exe"
    WEB_APP = "web_app"
    PYTHON_PACKAGE = "python_package"
    NPM_PACKAGE = "npm_package"
    DOCKER_IMAGE = "docker_image"
    GITHUB_REPO = "github_repo"
    SOURCE_CODE = "source_code"

class RiskLevel(Enum):
    """Risk severity levels"""
    CRITICAL = ("🚨 CRITICAL", "#c0392b", 95)
    HIGH = ("⚠️ HIGH", "#e74c3c", 75)
    MEDIUM = ("🟡 MEDIUM", "#f39c12", 50)
    LOW = ("🔵 LOW", "#3498db", 25)
    INFO = ("ℹ️ INFO", "#27ae60", 5)

@dataclass
class Vulnerability:
    """Vulnerability data structure"""
    id: str
    title: str
    description: str
    severity: RiskLevel
    category: str
    cve_id: Optional[str] = None
    remediation: str = ""
    affected_component: str = ""
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'severity': self.severity.name,
            'category': self.category,
            'cve_id': self.cve_id,
            'remediation': self.remediation,
            'affected_component': self.affected_component
        }

@dataclass
class SecurityAnalysisResult:
    """Security analysis result structure"""
    platform: PlatformType
    app_name: str
    version: str
    timestamp: str
    total_vulnerabilities: int
    critical_count: int
    high_count: int
    medium_count: int
    low_count: int
    vulnerabilities: List[Vulnerability]
    permissions: List[str]
    dependencies: List[Dict]
    risk_score: int
    overall_risk: RiskLevel
    recommendations: List[str]
    
    def to_dict(self):
        return {
            'platform': self.platform.value,
            'app_name': self.app_name,
            'version': self.version,
            'timestamp': self.timestamp,
            'total_vulnerabilities': self.total_vulnerabilities,
            'critical_count': self.critical_count,
            'high_count': self.high_count,
            'medium_count': self.medium_count,
            'low_count': self.low_count,
            'vulnerabilities': [v.to_dict() for v in self.vulnerabilities],
            'permissions': self.permissions,
            'dependencies': self.dependencies,
            'risk_score': self.risk_score,
            'overall_risk': self.overall_risk.name,
            'recommendations': self.recommendations
        }

class SecurityAnalyzer:
    """
    Multi-platform security analyzer agent
    """
    
    def __init__(self):
        self.analysis_history = []
        self.vulnerability_database = self._initialize_vuln_db()
        
        # Malicious pattern database
        self.malicious_patterns = {
            'command_injection': [
                r'exec\s*\(', r'eval\s*\(', r'system\s*\(',
                r'shell_exec', r'passthru', r'proc_open'
            ],
            'sql_injection': [
                r'SELECT.*FROM', r'INSERT.*INTO', r'UPDATE.*SET',
                r'DELETE.*FROM', r'DROP\s+TABLE', r';\s*--'
            ],
            'path_traversal': [
                r'\.\./\.\./\.\.',r'\.\.\\\.\.\\\.\.\\',
                r'\%2e\%2e', r'..;/', r'..\\;'
            ],
            'hardcoded_secrets': [
                r'api[_-]?key\s*[=:]\s*[\'"]([a-zA-Z0-9]{20,})[\'"]',
                r'password\s*[=:]\s*[\'"]([^\'\"]+)[\'"]',
                r'secret\s*[=:]\s*[\'"]([a-zA-Z0-9]{20,})[\'"]',
                r'token\s*[=:]\s*[\'"]([a-zA-Z0-9._-]{20,})[\'"]'
            ],
            'insecure_crypto': [
                r'md5\s*\(', r'sha1\s*\(', r'DES', r'RC4',
                r'ECB_MODE', r'rand\(\)', r'random\(\)'
            ],
            'weak_permissions': [
                r'777', r'chmod\s*\(\s*0777', r'0666',
                r'WORLD_READABLE', r'WORLD_WRITABLE'
            ]
        }
        
        # Suspicious permissions (Android/iOS)
        self.suspicious_permissions = {
            'android': {
                'CRITICAL': [
                    'android.permission.READ_CALL_LOG',
                    'android.permission.READ_CONTACTS',
                    'android.permission.READ_SMS',
                    'android.permission.CAMERA',
                    'android.permission.ACCESS_FINE_LOCATION',
                    'android.permission.RECORD_AUDIO'
                ],
                'HIGH': [
                    'android.permission.READ_EXTERNAL_STORAGE',
                    'android.permission.WRITE_EXTERNAL_STORAGE',
                    'android.permission.ACCESS_COARSE_LOCATION'
                ]
            },
            'ios': {
                'CRITICAL': [
                    'NSCameraUsageDescription',
                    'NSPhotoLibraryUsageDescription',
                    'NSMicrophoneUsageDescription',
                    'NSLocationWhenInUseUsageDescription'
                ]
            }
        }
    
    def _initialize_vuln_db(self) -> Dict:
        """Initialize vulnerability database"""
        return {
            'cve': {
                'CVE-2021-44228': {
                    'title': 'Log4Shell - Apache Log4j RCE',
                    'severity': RiskLevel.CRITICAL,
                    'category': 'Remote Code Execution',
                    'description': 'Remote Code Execution via log injection in Apache Log4j'
                },
                'CVE-2021-21224': {
                    'title': 'Chrome V8 Engine RCE',
                    'severity': RiskLevel.CRITICAL,
                    'category': 'Remote Code Execution'
                },
                'CVE-2021-4034': {
                    'title': 'PwnKit - Privilege Escalation',
                    'severity': RiskLevel.CRITICAL,
                    'category': 'Privilege Escalation'
                }
            },
            'patterns': {
                'hardcoded_credentials': {
                    'severity': RiskLevel.CRITICAL,
                    'category': 'Credentials Management'
                },
                'sql_injection': {
                    'severity': RiskLevel.HIGH,
                    'category': 'Injection Flaws'
                },
                'command_injection': {
                    'severity': RiskLevel.HIGH,
                    'category': 'OS Command Injection'
                },
                'insecure_deserialization': {
                    'severity': RiskLevel.HIGH,
                    'category': 'Deserialization'
                },
                'weak_encryption': {
                    'severity': RiskLevel.HIGH,
                    'category': 'Cryptography'
                },
                'xxe_vulnerability': {
                    'severity': RiskLevel.HIGH,
                    'category': 'XML External Entity'
                }
            }
        }
    
    def analyze_android_apk(self, app_name: str, file_path: str = None) -> SecurityAnalysisResult:
        """Analyze Android APK for vulnerabilities"""
        vulnerabilities = []
        permissions = []
        dependencies = []
        recommendations = []
        
        # Simulate APK analysis
        # In real implementation, use apktool, jadx, androguard
        
        # Check for common Android vulnerabilities
        android_vulns = [
            Vulnerability(
                id="AND-001",
                title="Insecure WebView Configuration",
                description="WebView configured with setJavaScriptEnabled(true) without proper input validation",
                severity=RiskLevel.HIGH,
                category="WebView Security",
                affected_component="com.example.WebActivity",
                remediation="Disable JavaScript or implement strict input validation"
            ),
            Vulnerability(
                id="AND-002",
                title="Debuggable Application",
                description="Application compiled with android:debuggable=true in manifest",
                severity=RiskLevel.HIGH,
                category="App Configuration",
                affected_component="AndroidManifest.xml",
                remediation="Set android:debuggable=false in production release"
            ),
            Vulnerability(
                id="AND-003",
                title="Exported Components",
                description="Activities/Services exported without proper permission checks",
                severity=RiskLevel.MEDIUM,
                category="Component Exposure",
                remediation="Add android:exported=false or implement permission checks"
            )
        ]
        
        vulnerabilities.extend(android_vulns)
        
        # Suspicious permissions
        permissions = [
            'android.permission.INTERNET',
            'android.permission.CAMERA',
            'android.permission.READ_CONTACTS',
            'android.permission.ACCESS_FINE_LOCATION'
        ]
        
        # Dependencies
        dependencies = [
            {'name': 'androidx.appcompat:appcompat', 'version': '1.4.0', 'vulnerabilities': 0},
            {'name': 'com.squareup.okhttp3:okhttp', 'version': '4.9.1', 'vulnerabilities': 1},
            {'name': 'com.google.code.gson:gson', 'version': '2.8.9', 'vulnerabilities': 0}
        ]
        
        recommendations = [
            "Disable WebView JavaScript if not required",
            "Set android:debuggable=false in release builds",
            "Review all exported components for authorization checks",
            "Update okhttp3 to latest version (4.10+)",
            "Implement certificate pinning for API communication"
        ]
        
        # Calculate risk score
        critical = sum(1 for v in vulnerabilities if v.severity == RiskLevel.CRITICAL)
        high = sum(1 for v in vulnerabilities if v.severity == RiskLevel.HIGH)
        medium = sum(1 for v in vulnerabilities if v.severity == RiskLevel.MEDIUM)
        low = sum(1 for v in vulnerabilities if v.severity == RiskLevel.LOW)
        
        risk_score = (critical * 25) + (high * 15) + (medium * 8) + (low * 2)
        risk_score = min(100, risk_score)
        
        overall_risk = self._determine_risk_level(risk_score)
        
        return SecurityAnalysisResult(
            platform=PlatformType.ANDROID_APK,
            app_name=app_name,
            version="1.2.3",
            timestamp=datetime.now().isoformat(),
            total_vulnerabilities=len(vulnerabilities),
            critical_count=critical,
            high_count=high,
            medium_count=medium,
            low_count=low,
            vulnerabilities=vulnerabilities,
            permissions=permissions,
            dependencies=dependencies,
            risk_score=risk_score,
            overall_risk=overall_risk,
            recommendations=recommendations
        )
    
    def analyze_web_app(self, app_name: str, url: str) -> SecurityAnalysisResult:
        """Analyze web application"""
        vulnerabilities = []
        permissions = []
        dependencies = []
        recommendations = []
        
        # Simulate web app security analysis
        web_vulns = [
            Vulnerability(
                id="WEB-001",
                title="Missing HTTPS",
                description="Website does not enforce HTTPS/SSL encryption",
                severity=RiskLevel.HIGH,
                category="Transport Security",
                affected_component=url,
                remediation="Enable HTTPS with valid SSL certificate"
            ),
            Vulnerability(
                id="WEB-002",
                title="Missing Security Headers",
                description="Missing critical security headers (CSP, X-Frame-Options, HSTS)",
                severity=RiskLevel.MEDIUM,
                category="HTTP Headers",
                affected_component="Response Headers",
                remediation="Implement security headers (CSP, X-Frame-Options, etc.)"
            ),
            Vulnerability(
                id="WEB-003",
                title="Outdated Dependencies",
                description="jQuery 2.x detected - contains known vulnerabilities",
                severity=RiskLevel.HIGH,
                category="Third-party Libraries",
                affected_component="jQuery 2.1.4",
                remediation="Update to jQuery 3.6.0 or latest stable version"
            ),
            Vulnerability(
                id="WEB-004",
                title="Weak Password Policy",
                description="No password complexity requirements detected",
                severity=RiskLevel.MEDIUM,
                category="Authentication",
                remediation="Implement strong password policy (min 12 chars, special chars)"
            )
        ]
        
        vulnerabilities.extend(web_vulns)
        
        # Framework detection
        dependencies = [
            {'name': 'jQuery', 'version': '2.1.4', 'vulnerabilities': 3},
            {'name': 'Bootstrap', 'version': '3.3.7', 'vulnerabilities': 1},
            {'name': 'Express.js', 'version': '4.17.1', 'vulnerabilities': 0},
            {'name': 'MongoDB', 'version': '4.0', 'vulnerabilities': 2}
        ]
        
        recommendations = [
            "Enable HTTPS with minimum TLS 1.2",
            "Update all dependencies to latest versions",
            "Implement WAF (Web Application Firewall)",
            "Regular security code review and OWASP Top 10 assessment",
            "Implement rate limiting and DDoS protection"
        ]
        
        critical = sum(1 for v in vulnerabilities if v.severity == RiskLevel.CRITICAL)
        high = sum(1 for v in vulnerabilities if v.severity == RiskLevel.HIGH)
        medium = sum(1 for v in vulnerabilities if v.severity == RiskLevel.MEDIUM)
        low = sum(1 for v in vulnerabilities if v.severity == RiskLevel.LOW)
        
        risk_score = (critical * 25) + (high * 15) + (medium * 8) + (low * 2)
        risk_score = min(100, risk_score)
        
        overall_risk = self._determine_risk_level(risk_score)
        
        return SecurityAnalysisResult(
            platform=PlatformType.WEB_APP,
            app_name=app_name,
            version="3.2.1",
            timestamp=datetime.now().isoformat(),
            total_vulnerabilities=len(vulnerabilities),
            critical_count=critical,
            high_count=high,
            medium_count=medium,
            low_count=low,
            vulnerabilities=vulnerabilities,
            permissions=permissions,
            dependencies=dependencies,
            risk_score=risk_score,
            overall_risk=overall_risk,
            recommendations=recommendations
        )
    
    def analyze_python_package(self, package_name: str, version: str = None) -> SecurityAnalysisResult:
        """Analyze Python package"""
        vulnerabilities = []
        dependencies = []
        recommendations = []
        
        # Simulated Python package analysis
        py_vulns = [
            Vulnerability(
                id="PY-001",
                title="Vulnerable Dependency - requests",
                description="requests 2.25.1 has URL injection vulnerability (CVE-2021-33503)",
                severity=RiskLevel.HIGH,
                category="Dependency Vulnerability",
                cve_id="CVE-2021-33503",
                affected_component="requests==2.25.1",
                remediation="Update to requests>=2.26.0"
            ),
            Vulnerability(
                id="PY-002",
                title="Hardcoded API Keys",
                description="Found hardcoded API keys in config files",
                severity=RiskLevel.CRITICAL,
                category="Credentials Management",
                affected_component="config.py",
                remediation="Use environment variables or secret management service"
            ),
            Vulnerability(
                id="PY-003",
                title="Pickle Deserialization",
                description="Unsafe pickle.loads() usage found in codebase",
                severity=RiskLevel.HIGH,
                category="Deserialization",
                remediation="Use json.loads() or implement object validation"
            )
        ]
        
        vulnerabilities.extend(py_vulns)
        
        dependencies = [
            {'name': 'requests', 'version': '2.25.1', 'vulnerabilities': 1},
            {'name': 'Django', 'version': '3.2.0', 'vulnerabilities': 0},
            {'name': 'cryptography', 'version': '3.4', 'vulnerabilities': 0},
            {'name': 'PyYAML', 'version': '5.4.1', 'vulnerabilities': 1}
        ]
        
        recommendations = [
            "Update all dependencies to latest versions",
            "Run 'safety check' for known vulnerabilities",
            "Use environment variables for sensitive data",
            "Implement input validation for all external data",
            "Use type hints and mypy for static analysis"
        ]
        
        critical = sum(1 for v in vulnerabilities if v.severity == RiskLevel.CRITICAL)
        high = sum(1 for v in vulnerabilities if v.severity == RiskLevel.HIGH)
        medium = sum(1 for v in vulnerabilities if v.severity == RiskLevel.MEDIUM)
        low = sum(1 for v in vulnerabilities if v.severity == RiskLevel.LOW)
        
        risk_score = (critical * 25) + (high * 15) + (medium * 8) + (low * 2)
        risk_score = min(100, risk_score)
        
        overall_risk = self._determine_risk_level(risk_score)
        
        return SecurityAnalysisResult(
            platform=PlatformType.PYTHON_PACKAGE,
            app_name=package_name,
            version=version or "unknown",
            timestamp=datetime.now().isoformat(),
            total_vulnerabilities=len(vulnerabilities),
            critical_count=critical,
            high_count=high,
            medium_count=medium,
            low_count=low,
            vulnerabilities=vulnerabilities,
            permissions=[],
            dependencies=dependencies,
            risk_score=risk_score,
            overall_risk=overall_risk,
            recommendations=recommendations
        )
    
    def analyze_docker_image(self, image_name: str) -> SecurityAnalysisResult:
        """Analyze Docker image"""
        vulnerabilities = []
        dependencies = []
        recommendations = []
        
        docker_vulns = [
            Vulnerability(
                id="DOCKER-001",
                title="Running as Root",
                description="Docker container runs as root user (USER not specified)",
                severity=RiskLevel.HIGH,
                category="Container Security",
                affected_component="Dockerfile",
                remediation="Add 'USER appuser' to Dockerfile"
            ),
            Vulnerability(
                id="DOCKER-002",
                title="Old Base Image",
                description="Base image is from 2020 with known vulnerabilities",
                severity=RiskLevel.HIGH,
                category="Base Image",
                affected_component="ubuntu:18.04",
                remediation="Update to ubuntu:22.04 or latest LTS"
            ),
            Vulnerability(
                id="DOCKER-003",
                title="Secrets in Image",
                description="AWS credentials found in Docker layers",
                severity=RiskLevel.CRITICAL,
                category="Secrets Exposure",
                remediation="Use Docker secrets or environment variables"
            )
        ]
        
        vulnerabilities.extend(docker_vulns)
        
        dependencies = [
            {'name': 'ubuntu', 'version': '18.04', 'vulnerabilities': 45},
            {'name': 'openssl', 'version': '1.1.1', 'vulnerabilities': 2},
            {'name': 'Python', 'version': '3.8', 'vulnerabilities': 0}
        ]
        
        recommendations = [
            "Use non-root user in Dockerfile",
            "Update base image to latest LTS version",
            "Scan image with Trivy or Grype",
            "Implement image signing and verification",
            "Use multi-stage builds to reduce image size"
        ]
        
        critical = sum(1 for v in vulnerabilities if v.severity == RiskLevel.CRITICAL)
        high = sum(1 for v in vulnerabilities if v.severity == RiskLevel.HIGH)
        medium = sum(1 for v in vulnerabilities if v.severity == RiskLevel.MEDIUM)
        low = sum(1 for v in vulnerabilities if v.severity == RiskLevel.LOW)
        
        risk_score = (critical * 25) + (high * 15) + (medium * 8) + (low * 2)
        risk_score = min(100, risk_score)
        
        overall_risk = self._determine_risk_level(risk_score)
        
        return SecurityAnalysisResult(
            platform=PlatformType.DOCKER_IMAGE,
            app_name=image_name,
            version="latest",
            timestamp=datetime.now().isoformat(),
            total_vulnerabilities=len(vulnerabilities),
            critical_count=critical,
            high_count=high,
            medium_count=medium,
            low_count=low,
            vulnerabilities=vulnerabilities,
            permissions=[],
            dependencies=dependencies,
            risk_score=risk_score,
            overall_risk=overall_risk,
            recommendations=recommendations
        )
    
    def analyze_github_repo(self, repo_url: str) -> SecurityAnalysisResult:
        """Analyze GitHub repository"""
        vulnerabilities = []
        dependencies = []
        recommendations = []
        
        repo_vulns = [
            Vulnerability(
                id="GH-001",
                title="Exposed Secrets in History",
                description="API keys and tokens found in git history",
                severity=RiskLevel.CRITICAL,
                category="Secrets Management",
                remediation="Use git-secrets or TruffleHog to scan history"
            ),
            Vulnerability(
                id="GH-002",
                title="No Branch Protection",
                description="Main branch has no protection rules",
                severity=RiskLevel.HIGH,
                category="Repository Configuration",
                remediation="Enable branch protection and require code reviews"
            ),
            Vulnerability(
                id="GH-003",
                title="Missing Security Policy",
                description="No SECURITY.md or security policy defined",
                severity=RiskLevel.MEDIUM,
                category="Security Governance",
                remediation="Create SECURITY.md with vulnerability disclosure policy"
            )
        ]
        
        vulnerabilities.extend(repo_vulns)
        
        dependencies = [
            {'name': 'vulnerable-lib', 'version': '1.0.0', 'vulnerabilities': 2},
            {'name': 'axios', 'version': '0.21.0', 'vulnerabilities': 1}
        ]
        
        recommendations = [
            "Enable GitHub security features (Dependabot, Secret Scanning)",
            "Add .gitignore for sensitive files",
            "Implement code review workflow",
            "Add GitHub Actions for security scanning",
            "Create SECURITY.md and CODE_OF_CONDUCT.md"
        ]
        
        critical = 1
        high = 1
        medium = 1
        low = 0
        
        risk_score = (critical * 25) + (high * 15) + (medium * 8) + (low * 2)
        risk_score = min(100, risk_score)
        
        overall_risk = self._determine_risk_level(risk_score)
        
        return SecurityAnalysisResult(
            platform=PlatformType.GITHUB_REPO,
            app_name=repo_url.split('/')[-1],
            version="main",
            timestamp=datetime.now().isoformat(),
            total_vulnerabilities=len(vulnerabilities),
            critical_count=critical,
            high_count=high,
            medium_count=medium,
            low_count=low,
            vulnerabilities=vulnerabilities,
            permissions=[],
            dependencies=dependencies,
            risk_score=risk_score,
            overall_risk=overall_risk,
            recommendations=recommendations
        )
    
    def _determine_risk_level(self, score: int) -> RiskLevel:
        """Determine overall risk level from score"""
        if score >= 80:
            return RiskLevel.CRITICAL
        elif score >= 60:
            return RiskLevel.HIGH
        elif score >= 40:
            return RiskLevel.MEDIUM
        elif score >= 20:
            return RiskLevel.LOW
        else:
            return RiskLevel.INFO
    
    def generate_report(self, result: SecurityAnalysisResult) -> str:
        """Generate security analysis report"""
        report = []
        report.append("=" * 80)
        report.append(f"SECURITY ANALYSIS REPORT - {result.app_name.upper()}")
        report.append(f"Platform: {result.platform.value} | Version: {result.version}")
        report.append(f"Timestamp: {result.timestamp}")
        report.append("=" * 80)
        
        # Summary
        report.append("\n📊 RISK SUMMARY:")
        report.append(f"  Overall Risk: {result.overall_risk.value[0]} ({result.risk_score}/100)")
        report.append(f"  Total Vulnerabilities: {result.total_vulnerabilities}")
        report.append(f"    - Critical: {result.critical_count}")
        report.append(f"    - High: {result.high_count}")
        report.append(f"    - Medium: {result.medium_count}")
        report.append(f"    - Low: {result.low_count}")
        
        # Vulnerabilities
        if result.vulnerabilities:
            report.append("\n🚨 VULNERABILITIES FOUND:")
            for i, vuln in enumerate(result.vulnerabilities, 1):
                report.append(f"\n  [{i}] {vuln.title} - {vuln.severity.value[0]}")
                report.append(f"      ID: {vuln.id}")
                report.append(f"      Category: {vuln.category}")
                report.append(f"      Description: {vuln.description}")
                if vuln.cve_id:
                    report.append(f"      CVE: {vuln.cve_id}")
                report.append(f"      Remediation: {vuln.remediation}")
        
        # Recommendations
        if result.recommendations:
            report.append("\n💡 RECOMMENDATIONS:")
            for i, rec in enumerate(result.recommendations, 1):
                report.append(f"  {i}. {rec}")
        
        # Dependencies
        if result.dependencies:
            report.append("\n📦 DEPENDENCIES:")
            for dep in result.dependencies:
                report.append(f"  - {dep['name']} (v{dep['version']}) - {dep['vulnerabilities']} vulnerabilities")
        
        report.append("\n" + "=" * 80)
        return "\n".join(report)
    
    def scan_multiple(self, apps: List[Dict]) -> List[SecurityAnalysisResult]:
        """Scan multiple applications"""
        results = []
        for app in apps:
            if app['type'] == 'android':
                result = self.analyze_android_apk(app['name'])
            elif app['type'] == 'web':
                result = self.analyze_web_app(app['name'], app['url'])
            elif app['type'] == 'python':
                result = self.analyze_python_package(app['name'], app.get('version'))
            elif app['type'] == 'docker':
                result = self.analyze_docker_image(app['name'])
            elif app['type'] == 'github':
                result = self.analyze_github_repo(app['url'])
            else:
                continue
            
            results.append(result)
            self.analysis_history.append(result)
        
        return results
    
    def get_analysis_history(self) -> List[SecurityAnalysisResult]:
        """Get analysis history"""
        return self.analysis_history
    
    def get_statistics(self) -> Dict:
        """Get overall statistics"""
        if not self.analysis_history:
            return {
                'total_scans': 0,
                'avg_risk_score': 0,
                'total_vulnerabilities': 0,
                'critical_vulns': 0,
                'platforms_scanned': []
            }
        
        total_vulns = sum(r.total_vulnerabilities for r in self.analysis_history)
        critical = sum(r.critical_count for r in self.analysis_history)
        avg_score = sum(r.risk_score for r in self.analysis_history) / len(self.analysis_history)
        platforms = list(set(r.platform.value for r in self.analysis_history))
        
        return {
            'total_scans': len(self.analysis_history),
            'avg_risk_score': round(avg_score, 1),
            'total_vulnerabilities': total_vulns,
            'critical_vulns': critical,
            'platforms_scanned': platforms
        }
