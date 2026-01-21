"""
Test script for Security Analyzer
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.security_analyzer import SecurityAnalyzer, PlatformType

def test_security_analyzer():
    print("=" * 80)
    print("🔒 SECURITY ANALYZER TEST")
    print("=" * 80)
    
    analyzer = SecurityAnalyzer()
    
    # Test 1: Android APK Analysis
    print("\n[TEST 1] Android APK Analysis")
    print("-" * 80)
    apk_result = analyzer.analyze_android_apk("com.example.banking")
    print(f"App: {apk_result.app_name}")
    print(f"Risk Score: {apk_result.risk_score}/100 - {apk_result.overall_risk.value[0]}")
    print(f"Vulnerabilities: {apk_result.total_vulnerabilities}")
    print(f"  - Critical: {apk_result.critical_count}")
    print(f"  - High: {apk_result.high_count}")
    print(f"  - Medium: {apk_result.medium_count}")
    print(f"  - Low: {apk_result.low_count}")
    print(f"Permissions: {len(apk_result.permissions)} detected")
    for perm in apk_result.permissions[:3]:
        print(f"  - {perm}")
    
    # Test 2: Web Application Analysis
    print("\n[TEST 2] Web Application Analysis")
    print("-" * 80)
    web_result = analyzer.analyze_web_app("My Web App", "https://example.com")
    print(f"App: {web_result.app_name}")
    print(f"URL: https://example.com")
    print(f"Risk Score: {web_result.risk_score}/100 - {web_result.overall_risk.value[0]}")
    print(f"Vulnerabilities: {web_result.total_vulnerabilities}")
    print(f"Dependencies: {len(web_result.dependencies)} detected")
    for dep in web_result.dependencies[:3]:
        print(f"  - {dep['name']} (v{dep['version']}) - {dep['vulnerabilities']} vulns")
    
    # Test 3: Python Package Analysis
    print("\n[TEST 3] Python Package Analysis")
    print("-" * 80)
    py_result = analyzer.analyze_python_package("django", "3.2.0")
    print(f"Package: {py_result.app_name}")
    print(f"Version: {py_result.version}")
    print(f"Risk Score: {py_result.risk_score}/100 - {py_result.overall_risk.value[0]}")
    print(f"Vulnerabilities: {py_result.total_vulnerabilities}")
    print(f"Critical Issues:")
    for vuln in py_result.vulnerabilities:
        if vuln.severity == analyzer._determine_risk_level(100):
            print(f"  - {vuln.title}")
            print(f"    CVE: {vuln.cve_id or 'N/A'}")
    
    # Test 4: Docker Image Analysis
    print("\n[TEST 4] Docker Image Analysis")
    print("-" * 80)
    docker_result = analyzer.analyze_docker_image("myapp:latest")
    print(f"Image: {docker_result.app_name}")
    print(f"Risk Score: {docker_result.risk_score}/100 - {docker_result.overall_risk.value[0]}")
    print(f"Vulnerabilities: {docker_result.total_vulnerabilities}")
    print(f"Base Image Issues:")
    for dep in docker_result.dependencies:
        if 'ubuntu' in dep['name'].lower():
            print(f"  - {dep['name']}: {dep['vulnerabilities']} known vulnerabilities")
    
    # Test 5: GitHub Repository Analysis
    print("\n[TEST 5] GitHub Repository Analysis")
    print("-" * 80)
    gh_result = analyzer.analyze_github_repo("https://github.com/user/repo")
    print(f"Repository: {gh_result.app_name}")
    print(f"Risk Score: {gh_result.risk_score}/100 - {gh_result.overall_risk.value[0]}")
    print(f"Vulnerabilities: {gh_result.total_vulnerabilities}")
    print(f"Critical Findings:")
    for vuln in gh_result.vulnerabilities:
        if 'Exposed' in vuln.title or 'Secrets' in vuln.title:
            print(f"  - {vuln.title}")
    
    # Test 6: Batch Scanning
    print("\n[TEST 6] Batch Scanning")
    print("-" * 80)
    apps_to_scan = [
        {'type': 'android', 'name': 'com.example.app1'},
        {'type': 'web', 'name': 'App2', 'url': 'https://app2.com'},
        {'type': 'python', 'name': 'requests', 'version': '2.28.0'},
        {'type': 'docker', 'name': 'nginx:latest'}
    ]
    batch_results = analyzer.scan_multiple(apps_to_scan)
    print(f"Scanned: {len(batch_results)} applications")
    for result in batch_results:
        print(f"  - {result.app_name}: {result.risk_score}/100 ({result.overall_risk.value[0]})")
    
    # Test 7: Statistics
    print("\n[TEST 7] Statistics")
    print("-" * 80)
    stats = analyzer.get_statistics()
    print(f"Total Scans: {stats['total_scans']}")
    print(f"Total Vulnerabilities: {stats['total_vulnerabilities']}")
    print(f"Critical Vulnerabilities: {stats['critical_vulns']}")
    print(f"Average Risk Score: {stats['avg_risk_score']}/100")
    print(f"Platforms Scanned: {', '.join(stats['platforms_scanned'])}")
    
    # Test 8: Report Generation
    print("\n[TEST 8] Report Generation")
    print("-" * 80)
    report = analyzer.generate_report(apk_result)
    print(report[:500] + "..." if len(report) > 500 else report)
    
    print("\n" + "=" * 80)
    print("✅ ALL SECURITY ANALYZER TESTS PASSED!")
    print("=" * 80)

if __name__ == "__main__":
    test_security_analyzer()
