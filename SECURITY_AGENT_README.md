# 🔒 Application Security Analyzer Agent

## Overview

**AI-Powered Application Security Analyzer** is an enterprise-grade vulnerability scanning system that performs automated security assessments across multiple application platforms. It combines vulnerability detection, malicious code analysis, permission scanning, and dependency vulnerability checking into a unified dashboard.

## 🎯 Key Features

### Multi-Platform Support
- **Android APK** - Permission analysis, debuggable detection, exported components
- **iOS IPA** - Privacy descriptor validation, capability analysis
- **Web Applications** - HTTPS validation, security headers, outdated dependencies
- **Python Packages** - Dependency vulnerabilities, unsafe patterns
- **npm Packages** - Known vulnerabilities, malicious dependencies
- **Docker Images** - Base image vulnerabilities, root user detection
- **GitHub Repositories** - Secret exposure, branch protection, policy validation

### Analysis Engines

#### 1. **Vulnerability Detection**
- CVE database integration
- Known vulnerability patterns
- CVSS severity scoring
- Actionable remediation guidance

#### 2. **Permission Analysis**
- Android permission risk assessment
- iOS privacy descriptor validation
- Suspicious permission combinations

#### 3. **Dependency Scanning**
- Transitive dependency analysis
- Version vulnerability mapping
- Supply chain risk assessment

#### 4. **Malware Pattern Detection**
- Command injection patterns
- SQL injection signatures
- Path traversal detection
- Hardcoded secrets discovery
- Insecure cryptography usage
- Weak file permissions

### Reporting & Compliance

- **Risk Scoring** (0-100 scale with severity levels)
- **Detailed Vulnerability Reports** with CVE references
- **Remediation Recommendations** for each issue
- **Batch Scan Reports** for enterprise audits
- **History Tracking** with timestamp and trend analysis
- **Export Capabilities** (PDF, CSV, JSON)

## 🏗️ Architecture

### Core Components

```
src/security_analyzer.py
├── SecurityAnalyzer (Main class)
├── PlatformType (Enum)
├── RiskLevel (Enum)
├── Vulnerability (DataClass)
└── SecurityAnalysisResult (DataClass)
```

### Streamlit Dashboard

```
app/app.py
└── security_agent_page()
    ├── Tab 1: Single Scan
    │   ├── Platform Selector
    │   ├── Input Validation
    │   └── Real-time Results
    ├── Tab 2: Batch Scan
    │   ├── CSV Upload
    │   ├── Multi-app Analysis
    │   └── Report Generation
    ├── Tab 3: Analysis History
    │   ├── Scan Timeline
    │   ├── Trend Analysis
    │   └── Detailed Reports
    └── Tab 4: Statistics
        ├── Overall Metrics
        ├── Platform Distribution
        └── Vulnerability Summary
```

## 📊 Risk Assessment Model

### Risk Score Calculation

```
Risk Score = (Critical × 25) + (High × 15) + (Medium × 8) + (Low × 2)
Risk Score = min(100, Raw Score)
```

### Severity Levels

| Level | Score Range | Color | Priority |
|-------|-------------|-------|----------|
| 🚨 CRITICAL | 80-100 | Red (#c0392b) | Immediate |
| ⚠️ HIGH | 60-79 | Orange (#e74c3c) | Urgent |
| 🟡 MEDIUM | 40-59 | Yellow (#f39c12) | Important |
| 🔵 LOW | 20-39 | Blue (#3498db) | Monitor |
| ℹ️ INFO | 0-19 | Green (#27ae60) | Note |

## 🔍 Vulnerability Categories

### Android Security Issues
1. **Insecure WebView** - JavaScript enabled without validation
2. **Debuggable App** - android:debuggable=true in production
3. **Exported Components** - Activities/Services without permission checks
4. **Weak Crypto** - Use of MD5, SHA1, DES
5. **Hardcoded Credentials** - API keys in source code

### Web Application Issues
1. **Missing HTTPS** - No SSL/TLS encryption
2. **Missing Security Headers** - CSP, X-Frame-Options, HSTS
3. **Outdated Dependencies** - Old jQuery, Bootstrap versions
4. **Weak Password Policy** - No complexity requirements
5. **SQL Injection** - Unvalidated user input in queries

### Python Package Issues
1. **Vulnerable Dependencies** - requests, PyYAML with CVEs
2. **Hardcoded Secrets** - API keys, tokens in config
3. **Unsafe Deserialization** - pickle.loads() on untrusted data
4. **Weak Cryptography** - hashlib.md5() usage
5. **Missing Input Validation** - Direct eval/exec calls

### Docker Container Issues
1. **Root User** - Container runs as root (USER not set)
2. **Old Base Image** - ubuntu:18.04 with known vulnerabilities
3. **Secrets in Layers** - AWS credentials in Docker build
4. **Missing Health Checks** - No HEALTHCHECK directive
5. **Exposed Ports** - Unnecessary ports exposed

### GitHub Repository Issues
1. **Exposed Secrets** - API keys in git history
2. **No Branch Protection** - Main branch unprotected
3. **Missing Security Policy** - No SECURITY.md file
4. **Vulnerable Dependencies** - Dependabot alerts ignored
5. **Public Secrets** - Credentials in public repos

## 💻 Usage

### Single Application Scan

```python
from src.security_analyzer import SecurityAnalyzer

analyzer = SecurityAnalyzer()

# Android APK
result = analyzer.analyze_android_apk("com.example.app")

# Web App
result = analyzer.analyze_web_app("MyApp", "https://example.com")

# Python Package
result = analyzer.analyze_python_package("django", "3.2.0")

# Docker Image
result = analyzer.analyze_docker_image("myapp:latest")

# GitHub Repo
result = analyzer.analyze_github_repo("https://github.com/user/repo")
```

### Batch Scanning

```python
apps = [
    {'type': 'android', 'name': 'com.example.app1'},
    {'type': 'web', 'name': 'App2', 'url': 'https://app2.com'},
    {'type': 'python', 'name': 'django', 'version': '3.2.0'},
    {'type': 'docker', 'name': 'nginx:latest'}
]

results = analyzer.scan_multiple(apps)
```

### Report Generation

```python
report = analyzer.generate_report(result)
print(report)
```

### Statistics & History

```python
# Get analysis history
history = analyzer.get_analysis_history()

# Get overall statistics
stats = analyzer.get_statistics()
print(f"Total Scans: {stats['total_scans']}")
print(f"Critical Vulns: {stats['critical_vulns']}")
print(f"Avg Risk Score: {stats['avg_risk_score']}")
```

## 🚀 Streamlit Dashboard

### Access the Dashboard

```bash
streamlit run app/app.py
# Visit http://localhost:8501
# Navigate to "🔒 Security Agent" tab
```

### Dashboard Features

1. **Single Scan Tab**
   - Select platform type
   - Input application details
   - View real-time risk assessment
   - Display vulnerability summary

2. **Batch Scan Tab**
   - Upload CSV with multiple apps
   - Automated multi-platform scanning
   - Comparative risk analysis
   - Download comprehensive report

3. **Analysis History Tab**
   - Timeline of all scans
   - Quick access to previous results
   - Trend analysis over time
   - Full report retrieval

4. **Statistics Tab**
   - Overall vulnerability metrics
   - Platform distribution
   - Risk score trends
   - Critical issues summary

## 📋 CSV Format for Batch Scanning

```csv
type,name,url,version
android,com.example.app1,,
web,MyWebApp,https://myapp.com,
python,django,,3.2.0
python,requests,,2.28.0
docker,nginx,latest,
github,MyProject,https://github.com/user/repo,
```

## 🔧 Integration Points

### Future API Integrations

- **VirusTotal API** - File hash reputation checking
- **NVD Database** - CVE lookups and CVSS scoring
- **YARA Rules** - Malware pattern matching
- **Software Composition Analysis** - Bill of Materials generation
- **SAST Integration** - Static application security testing

## 📊 Output Formats

### JSON Report
```json
{
  "platform": "web_app",
  "app_name": "MyApp",
  "risk_score": 65,
  "overall_risk": "HIGH",
  "vulnerabilities": [
    {
      "id": "WEB-001",
      "title": "Missing HTTPS",
      "severity": "HIGH",
      "cve_id": null,
      "remediation": "Enable HTTPS with valid SSL"
    }
  ]
}
```

### Text Report
```
================================================================================
SECURITY ANALYSIS REPORT - MYAPP
Platform: web_app
Risk Score: 65/100 - ⚠️ HIGH

🚨 VULNERABILITIES FOUND:
  [1] Missing HTTPS - ⚠️ HIGH
  [2] Outdated Dependencies - ⚠️ HIGH
  
💡 RECOMMENDATIONS:
  1. Enable HTTPS...
  2. Update jQuery...
================================================================================
```

## 🛡️ Security Best Practices

1. **Regular Scanning**
   - Schedule weekly security scans
   - Monitor dependency updates continuously
   - Track vulnerability trends

2. **Remediation Workflow**
   - Prioritize critical vulnerabilities
   - Document remediation steps
   - Test fixes in staging
   - Deploy to production

3. **CI/CD Integration**
   - Run security scans on every commit
   - Block deployments on critical findings
   - Generate compliance reports

4. **Compliance & Governance**
   - Maintain audit trails
   - Track remediation progress
   - Generate compliance reports
   - Conduct security reviews

## 📈 Metrics & KPIs

- **Time to Remediation** - Average time from discovery to fix
- **Vulnerability Density** - Vulnerabilities per 1000 lines of code
- **Risk Trend** - Improving/declining security posture
- **Coverage** - Percentage of applications scanned
- **False Positive Rate** - Accuracy of vulnerability detection

## 🔒 Data Privacy

- No sensitive data stored in reports
- Local analysis, no cloud transmission
- Credentials not logged
- Clean temporary files
- Compliant with security standards

## 📝 Limitations

- Requires file access for local analysis
- API rate limiting for external services
- Accuracy depends on vulnerability database
- Some advanced analyses need additional tools

## 🚀 Roadmap

- [ ] VirusTotal integration
- [ ] Machine learning-based risk prediction
- [ ] Custom vulnerability rules
- [ ] SARIF report format
- [ ] Slack/Teams notifications
- [ ] Web UI for remote scanning
- [ ] Mobile app for on-the-go scanning

## 📞 Support & Contributions

For issues, questions, or contributions, please refer to the project documentation or contact the security team.

## 📄 License

This project is part of the VulnGuard AI Suite.

---

**Last Updated:** January 12, 2026  
**Version:** 1.0  
**Status:** Production Ready ✅
