"""
Analysis services for TrustRail AI platform.

Contains the core analysis engine that performs security scanning
and calls Claude 3.5 Sonnet for AI-powered analysis.
"""

import re
import json
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import SecurityAudit, RiskReport, Finding, RemediationSuggestion
from ..core.models import Project

logger = logging.getLogger('apps.audit')


class AnalysisService:
    """Core analysis service for security scanning."""
    
    def __init__(self):
        self.secret_patterns = self._load_secret_patterns()
        self.pii_patterns = self._load_pii_patterns()
    
    def _load_secret_patterns(self) -> Dict[str, str]:
        """Load regex patterns for detecting secrets."""
        return {
            'api_key': r'api[_-]?key["\']?\s*[:=]\s*["\']?[a-zA-Z0-9]{20,}["\']?',
            'password': r'password["\']?\s*[:=]\s*["\'][^"\']{6,}["\']',
            'token': r'token["\']?\s*[:=]\s*["\'][a-zA-Z0-9]{10,}["\']',
            'secret': r'secret["\']?\s*[:=]\s*["\'][a-zA-Z0-9]{10,}["\']',
            'private_key': r'-----BEGIN PRIVATE KEY-----',
            'aws_key': r'AKIA[0-9A-Z]{16}',
            'github_token': r'ghp_[a-zA-Z0-9]{36}',
            'slack_token': r'xox[baprs]-[0-9]{11}-[0-9]{11}-[a-zA-Z0-9]{24}',
        }
    
    def _load_pii_patterns(self) -> Dict[str, str]:
        """Load regex patterns for detecting PII."""
        return {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'\b(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}\b',
            'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
            'credit_card': r'\b(?:\d[ -]*?){13,16}\b',
            'ip_address': r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
        }
    
    def analyze_content(self, content: str, source_type: str, source_id: str, project: Project) -> SecurityAudit:
        """
        Perform comprehensive security analysis of content.
        
        Args:
            content: The content to analyze (code, prompt, etc.)
            source_type: Type of source (pr, commit, prompt, agent_action)
            source_id: Identifier for the source
            project: Project this analysis belongs to
            
        Returns:
            SecurityAudit instance with results
        """
        # Create audit record
        audit = SecurityAudit.objects.create(
            source_type=source_type,
            source_id=source_id,
            content=content,
            project=project
        )
        
        try:
            audit.mark_started()
            
            # Perform analysis
            findings = self._perform_analysis(content)
            
            # Calculate risk score
            risk_score = self._calculate_risk_score(findings)
            
            # Save results
            audit.mark_completed(findings=findings, risk_score=risk_score)
            
            # Create detailed reports
            self._create_detailed_reports(audit, findings)
            
            logger.info(f"Analysis completed for {source_type}:{source_id} - Risk Score: {risk_score}")
            
            return audit
            
        except Exception as e:
            logger.error(f"Analysis failed for {source_type}:{source_id} - Error: {str(e)}")
            audit.mark_failed(str(e))
            raise
    
    def _perform_analysis(self, content: str) -> Dict:
        """Perform multi-layer security analysis."""
        findings = {
            'timestamp': datetime.now().isoformat(),
            'total_findings': 0,
            'by_category': {},
            'by_severity': {},
            'details': []
        }
        
        # 1. Secret Detection
        secret_findings = self._detect_secrets(content)
        findings['details'].extend(secret_findings)
        
        # 2. PII Detection
        pii_findings = self._detect_pii(content)
        findings['details'].extend(pii_findings)
        
        # 3. Basic Code Analysis
        code_findings = self._analyze_code_patterns(content)
        findings['details'].extend(code_findings)
        
        # 4. AI Analysis with Claude
        if settings.CLAUDE_API_KEY:
            try:
                ai_findings = self._analyze_with_claude(content)
                findings['details'].extend(ai_findings)
            except Exception as e:
                logger.warning(f"AI analysis failed: {str(e)}")
                # Add fallback finding
                findings['details'].append({
                    'type': 'ai_analysis_error',
                    'title': 'AI Analysis Unavailable',
                    'description': 'Claude API is not available or configured',
                    'severity': 'info',
                    'confidence': 0.0,
                    'location': 'N/A'
                })
        
        # Calculate statistics
        findings['total_findings'] = len(findings['details'])
        
        # Group by category and severity
        for finding in findings['details']:
            category = finding.get('category', 'security')
            severity = finding.get('severity', 'info')
            
            if category not in findings['by_category']:
                findings['by_category'][category] = 0
            findings['by_category'][category] += 1
            
            if severity not in findings['by_severity']:
                findings['by_severity'][severity] = 0
            findings['by_severity'][severity] += 1
        
        return findings
    
    def _detect_secrets(self, content: str) -> List[Dict]:
        """Detect hardcoded secrets and credentials."""
        findings = []
        
        for secret_type, pattern in self.secret_patterns.items():
            matches = re.finditer(pattern, content, re.IGNORECASE)
            
            for match in matches:
                findings.append({
                    'type': 'hardcoded_secret',
                    'category': 'secrets',
                    'title': f'Hardcoded {secret_type.replace("_", " ").title()}',
                    'description': f'Potential hardcoded {secret_type} detected',
                    'severity': 'high' if secret_type in ['private_key', 'aws_key'] else 'medium',
                    'confidence': 0.8,
                    'location': f'Line {content[:match.start()].count(chr(10)) + 1}',
                    'evidence': match.group()[:50] + '...' if len(match.group()) > 50 else match.group()
                })
        
        return findings
    
    def _detect_pii(self, content: str) -> List[Dict]:
        """Detect Personally Identifiable Information."""
        findings = []
        
        for pii_type, pattern in self.pii_patterns.items():
            matches = re.finditer(pattern, content, re.IGNORECASE)
            
            for match in matches:
                findings.append({
                    'type': 'pii_exposure',
                    'category': 'pii',
                    'title': f'PII Exposure: {pii_type.replace("_", " ").title()}',
                    'description': f'Potential {pii_type} exposure detected',
                    'severity': 'high' if pii_type in ['ssn', 'credit_card'] else 'medium',
                    'confidence': 0.9,
                    'location': f'Line {content[:match.start()].count(chr(10)) + 1}',
                    'evidence': match.group()
                })
        
        return findings
    
    def _analyze_code_patterns(self, content: str) -> List[Dict]:
        """Analyze code for common security patterns."""
        findings = []
        
        # SQL Injection patterns
        sql_patterns = [
            r'execute\s*\(\s*["\'][^"\']*SELECT[^"\']*["\']',
            r'query\s*\(\s*["\'][^"\']*SELECT[^"\']*["\']',
        ]
        
        for pattern in sql_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                findings.append({
                    'type': 'sql_injection',
                    'category': 'security',
                    'title': 'Potential SQL Injection',
                    'description': 'Dynamic SQL query detected',
                    'severity': 'high',
                    'confidence': 0.6,
                    'location': f'Line {content[:match.start()].count(chr(10)) + 1}',
                    'evidence': match.group()[:50] + '...'
                })
        
        # Command injection patterns
        command_patterns = [
            r'exec\s*\(',
            r'subprocess\.call\s*\(',
            r'os\.system\s*\(',
        ]
        
        for pattern in command_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                findings.append({
                    'type': 'command_injection',
                    'category': 'security',
                    'title': 'Potential Command Injection',
                    'description': 'System command execution detected',
                    'severity': 'high',
                    'confidence': 0.7,
                    'location': f'Line {content[:match.start()].count(chr(10)) + 1}',
                    'evidence': match.group()
                })
        
        return findings
    
    def _analyze_with_claude(self, content: str) -> List[Dict]:
        """Analyze content using Claude 3.5 Sonnet."""
        try:
            import anthropic
            
            client = anthropic.Anthropic(api_key=settings.CLAUDE_API_KEY)
            
            prompt = f"""
            Analyze the following code/prompt for security vulnerabilities, compliance issues, and policy violations:

            Content:
            {content[:5000]}  # Limit to first 5000 chars to avoid token limits

            Please identify:
            1. Security vulnerabilities (XSS, injection, etc.)
            2. Compliance issues (data handling, encryption, etc.)
            3. Policy violations (unauthorized access, etc.)
            4. Overall risk assessment

            Return your analysis in JSON format with the following structure:
            {{
                "findings": [
                    {{
                        "type": "security_vulnerability|compliance_issue|policy_violation",
                        "category": "security|compliance|policy",
                        "title": "Brief title",
                        "description": "Detailed description",
                        "severity": "critical|high|medium|low|info",
                        "confidence": 0.0-1.0,
                        "location": "Line X or Section Y",
                        "evidence": "Relevant code snippet"
                    }}
                ]
            }}
            """
            
            response = client.messages.create(
                model=settings.CLAUDE_MODEL,
                max_tokens=1000,
                temperature=0,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            # Parse Claude's response
            try:
                response_text = response.content[0].text
                result = json.loads(response_text)
                
                # Format findings
                findings = []
                for finding in result.get('findings', []):
                    findings.append({
                        'type': finding.get('type', 'ai_analysis'),
                        'category': finding.get('category', 'security'),
                        'title': finding.get('title', 'AI Analysis Finding'),
                        'description': finding.get('description', ''),
                        'severity': finding.get('severity', 'medium'),
                        'confidence': finding.get('confidence', 0.5),
                        'location': finding.get('location', 'AI Analysis'),
                        'evidence': finding.get('evidence', '')
                    })
                
                return findings
                
            except json.JSONDecodeError:
                logger.warning("Failed to parse Claude response as JSON")
                return []
                
        except Exception as e:
            logger.error(f"Claude analysis failed: {str(e)}")
            return []
    
    def _calculate_risk_score(self, findings: Dict) -> float:
        """Calculate overall risk score based on findings."""
        if not findings.get('details'):
            return 0.0
        
        severity_weights = {
            'critical': 4.0,
            'high': 3.0,
            'medium': 2.0,
            'low': 1.0,
            'info': 0.5
        }
        
        total_weight = 0.0
        for finding in findings['details']:
            severity = finding.get('severity', 'info').lower()
            weight = severity_weights.get(severity, 0.5)
            confidence = finding.get('confidence', 0.5)
            
            # Adjust weight by confidence
            total_weight += weight * confidence
        
        # Normalize to 0-10 scale
        risk_score = min(total_weight, 10.0)
        return round(risk_score, 1)
    
    def _create_detailed_reports(self, audit: SecurityAudit, findings: Dict):
        """Create detailed RiskReport and Finding objects."""
        with transaction.atomic():
            for finding_data in findings.get('details', []):
                # Create RiskReport
                risk_report = RiskReport.objects.create(
                    audit=audit,
                    category=finding_data.get('category', 'security'),
                    severity=finding_data.get('severity', 'info'),
                    title=finding_data.get('title', 'Security Finding'),
                    description=finding_data.get('description', ''),
                    location=finding_data.get('location', 'N/A'),
                    remediation=self._generate_remediation(finding_data),
                    ai_confidence=finding_data.get('confidence', 0.0)
                )
                
                # Create Finding
                finding = Finding.objects.create(
                    audit=audit,
                    type=finding_data.get('type', 'security'),
                    title=finding_data.get('title', 'Security Finding'),
                    description=finding_data.get('description', ''),
                    location=finding_data.get('location', 'N/A'),
                    severity=finding_data.get('severity', 'info'),
                    confidence=finding_data.get('confidence', 0.0),
                    evidence=finding_data.get('evidence', '')
                )
                
                # Create Remediation Suggestion
                if settings.CLAUDE_API_KEY:
                    try:
                        suggestion = self._get_remediation_suggestion(finding_data)
                        RemediationSuggestion.objects.create(
                            finding=finding,
                            suggestion=suggestion,
                            code_example=self._get_code_example(finding_data)
                        )
                    except Exception as e:
                        logger.warning(f"Failed to create remediation suggestion: {str(e)}")
    
    def _generate_remediation(self, finding_data: Dict) -> str:
        """Generate basic remediation guidance."""
        finding_type = finding_data.get('type', '')
        
        remediation_map = {
            'hardcoded_secret': 'Remove hardcoded credentials and use environment variables or secure credential management.',
            'pii_exposure': 'Implement data masking or remove PII from code. Use secure data handling practices.',
            'sql_injection': 'Use parameterized queries or prepared statements to prevent SQL injection.',
            'command_injection': 'Validate and sanitize user input. Avoid dynamic command execution.',
        }
        
        return remediation_map.get(finding_type, 'Review and apply security best practices for this type of vulnerability.')
    
    def _get_remediation_suggestion(self, finding_data: Dict) -> str:
        """Get AI-generated remediation suggestion."""
        try:
            import anthropic
            
            client = anthropic.Anthropic(api_key=settings.CLAUDE_API_KEY)
            
            prompt = f"""
            Provide a detailed remediation suggestion for the following security finding:

            Type: {finding_data.get('type', 'security')}
            Title: {finding_data.get('title', '')}
            Description: {finding_data.get('description', '')}
            Severity: {finding_data.get('severity', 'medium')}

            Please provide:
            1. Step-by-step remediation instructions
            2. Best practices to prevent similar issues
            3. Code examples if applicable

            Keep the response concise and actionable.
            """
            
            response = client.messages.create(
                model=settings.CLAUDE_MODEL,
                max_tokens=500,
                temperature=0,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            return response.content[0].text
            
        except Exception as e:
            logger.error(f"Failed to get remediation suggestion: {str(e)}")
            return self._generate_remediation(finding_data)
    
    def _get_code_example(self, finding_data: Dict) -> str:
        """Get code example for remediation."""
        finding_type = finding_data.get('type', '')
        
        examples = {
            'sql_injection': '''
# Vulnerable code:
query = f"SELECT * FROM users WHERE id = {user_id}"

# Secure code:
cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
''',
            'command_injection': '''
# Vulnerable code:
os.system(f"ping {user_input}")

# Secure code:
subprocess.run(["ping", "-c", "1", user_input], check=True)
''',
            'hardcoded_secret': '''
# Vulnerable code:
api_key = "secret123"

# Secure code:
import os
api_key = os.environ.get("API_KEY")
''',
        }
        
        return examples.get(finding_type, 'See remediation instructions for code examples.')