# 🛡️ TrustRail AI: Architecture & Delivery Plan

## 1. Executive Summary

**TrustRail AI** is an AI TrustOps platform that acts as a "Guardian" for AI-assisted software development. It reviews AI-generated code, prompts, agent actions, and communication flows for security vulnerabilities, compliance violations, secrets exposure, and PII leakage before they reach production.

**Business Value:**
- Reduces security and compliance risk from AI-assisted delivery
- Provides explainable findings and remediation guidance
- Integrates into developer workflow with minimal friction
- Enables secure AI adoption in enterprise environments

**Technical Vision:**
- Production-grade Django backend with React frontend
- Claude 3.5 Sonnet-powered security analysis engine
- GitHub/GitLab webhook integration for seamless CI/CD
- Risk scoring and auto-remediation suggestions

---

## 2. Product Scope

### In-Scope (MVP - 48h Delivery)

| Feature | Description | Priority |
|---------|-------------|----------|
| **AI Code Review** | Automated Pull Request analysis for vulnerabilities in AI-generated code | P0 |
| **Secret & PII Guard** | Detection of hardcoded keys, tokens, and sensitive data in prompts and code | P0 |
| **Agent Behavior Audit** | Review of system prompts and tool permissions to prevent unauthorized agent actions | P0 |
| **Risk Scoring** | Assigning a safety score to each commit with explainable findings | P0 |
| **Auto-Remediation** | Providing AI-suggested fixes for detected security breaches | P1 |
| **GitHub Integration** | Webhook-based PR analysis with status checks | P0 |

### Post-MVP (Future Phases)

| Feature | Description |
|---------|-------------|
| **GitLab Integration** | Support for GitLab MR analysis |
| **Multi-LLM Analysis** | Support for multiple AI models (Claude, GPT-4, local models) |
| **Custom Policy Engine** | Organization-specific security policies and compliance rules |
| **Team Dashboard** | Analytics and reporting for security posture |
| **IDE Plugin** | Real-time analysis during code writing |
| **Agent Conversation Review** | Full conversation flow analysis for AI agents |
| **Compliance Frameworks** | SOC2, HIPAA, GDPR compliance checking |
| **Slack/Teams Integration** | Real-time alerts and notifications |

---

## 3. Domain Breakdown & Key Entities

### Core Domain Model

```
┌─────────────────────────────────────────────────────────────────┐
│                         TrustRail AI                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐       │
│  │   Analysis   │    │    Risk      │    │  Remediation │       │
│  │   Engine     │    │   Scoring    │    │   Engine     │       │
│  │              │    │              │    │              │       │
│  │ • Code Scan  │    │ • Severity   │    │ • Auto-fix   │       │
│  │ • Secret Det │    │ • Category   │    │ • Guidance   │       │
│  │ • PII Check  │    │ • Score      │    │ • Examples   │       │
│  └──────┬───────┘    └──────┬───────┘    └──────┬───────┘       │
│         │                   │                   │               │
│         └───────────────────┼───────────────────┘               │
│                             │                                   │
│                    ┌────────▼────────┐                         │
│                    │   Audit Trail   │                         │
│                    │                 │                         │
│                    │ • Findings      │                         │
│                    │ • History       │                         │
│                    │ • Reports       │                         │
│                    └─────────────────┘                         │
└─────────────────────────────────────────────────────────────────┘
```

### Key Entities

#### 1. SecurityAudit
Represents a comprehensive security analysis of AI-generated content.

```python
# Core fields
- id: UUID
- project: ForeignKey(Project)
- source_type: Enum[PR, COMMIT, PROMPT, AGENT_ACTION]
- source_id: str (GitHub PR number, commit SHA, etc.)
- content: Text (code, prompt, or agent conversation)
- status: Enum[PENDING, ANALYZING, COMPLETED, FAILED]
- risk_score: Float (0.0 - 10.0)
- findings: JSON (detailed analysis results)
- created_at: DateTime
- completed_at: DateTime
```

#### 2. RiskReport
Aggregated risk assessment and compliance report.

```python
# Core fields
- id: UUID
- audit: ForeignKey(SecurityAudit)
- category: Enum[SECURITY, COMPLIANCE, PII, SECRETS, POLICY]
- severity: Enum[CRITICAL, HIGH, MEDIUM, LOW, INFO]
- title: str
- description: str
- location: str (file:line or prompt section)
- remediation: str (suggested fix)
- ai_confidence: Float (0.0 - 1.0)
- is_resolved: Boolean
- resolved_at: DateTime
```

#### 3. Project
Represents a monitored software project.

```python
# Core fields
- id: UUID
- name: str
- repository_url: str
- provider: Enum[GITHUB, GITLAB, LOCAL]
- is_active: Boolean
- analysis_config: JSON (custom rules, thresholds)
- created_at: DateTime
```

#### 4. Policy
Organization-specific security policies.

```python
# Core fields
- id: UUID
- name: str
- description: str
- rules: JSON (policy rules)
- is_active: Boolean
- created_at: DateTime
```

#### 5. WebhookEvent
Tracks incoming webhook events from Git providers.

```python
# Core fields
- id: UUID
- provider: str
- event_type: str
- payload: JSON
- processed: Boolean
- created_at: DateTime
```

---

## 4. ASCII Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              TrustRail AI Architecture                       │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                         Client Layer                                 │    │
│  │  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐           │    │
│  │  │  React Web    │  │  GitHub App   │  │  CLI Tool     │           │    │
│  │  │  Dashboard    │  │  Integration  │  │  (Local)      │           │    │
│  │  └───────┬───────┘  └───────┬───────┘  └───────┬───────┘           │    │
│  └──────────┼──────────────────┼──────────────────┼───────────────────┘    │
│             │                  │                  │                         │
│             └──────────────────┼──────────────────┘                         │
│                                │                                             │
│  ┌─────────────────────────────▼───────────────────────────────────────────┐│
│  │                         API Gateway / Load Balancer                      ││
│  │                      (Nginx + Django + DRF)                             ││
│  └─────────────────────────────┬───────────────────────────────────────────┘│
│                                │                                             │
│  ┌─────────────────────────────▼───────────────────────────────────────────┐│
│  │                         Application Layer                                ││
│  │  ┌─────────────────────────────────────────────────────────────────┐   ││
│  │  │  Django REST Framework API                                       │   ││
│  │  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌───────────┐ │   ││
│  │  │  │ Audit API   │ │ Report API  │ │ Project API │ │ Policy API│ │   ││
│  │  │  └─────────────┘ └─────────────┘ └─────────────┘ └───────────┘ │   ││
│  │  └─────────────────────────────────────────────────────────────────┘   ││
│  │                                                                         ││
│  │  ┌─────────────────────────────────────────────────────────────────┐   ││
│  │  │  Background Workers (Celery + Redis)                            │   ││
│  │  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐               │   ││
│  │  │  │ Webhook     │ │ Analysis    │ │ Report      │               │   ││
│  │  │  │ Processor   │ │ Queue       │ │ Generator   │               │   ││
│  │  │  └─────────────┘ └─────────────┘ └─────────────┘               │   ││
│  │  └─────────────────────────────────────────────────────────────────┘   ││
│  │                                                                         ││
│  │  ┌─────────────────────────────────────────────────────────────────┐   ││
│  │  │  Analysis Engine (Core Intelligence)                            │   ││
│  │  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐               │   ││
│  │  │  │ Code        │ │ Secret &    │ │ Agent       │               │   ││
│  │  │  │ Analyzer    │ │ PII Scanner │ │ Behavior    │               │   ││
│  │  │  │ (Bandit,    │ │ (Regex +    │ │ Auditor     │               │   ││
│  │  │  │ Semgrep)    │ │ LLM)        │ │ (Prompt     │               │   ││
│  │  │  └─────────────┘ └─────────────┘ │ Analysis)   │               │   ││
│  │  │                                  └──────┬──────┘               │   ││
│  │  │                                         │                      │   ││
│  │  │  ┌─────────────────────────────────────▼──────────────────┐   │   ││
│  │  │  │           Claude 3.5 Sonnet Integration                 │   │   ││
│  │  │  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐       │   │   ││
│  │  │  │  │ Risk        │ │ Remediation │ │ Explanation │       │   │   ││
│  │  │  │  │ Scoring     │ │ Generator   │ │ Generator   │       │   │   ││
│  │  │  │  └─────────────┘ └─────────────┘ └─────────────┘       │   │   ││
│  │  │  └─────────────────────────────────────────────────────────┘   │   ││
│  │  └─────────────────────────────────────────────────────────────────┘   ││
│  └─────────────────────────────────────────────────────────────────────────┘│
│                                │                                             │
│  ┌─────────────────────────────▼───────────────────────────────────────────┐│
│  │                         Data Layer                                       ││
│  │  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐               ││
│  │  │  PostgreSQL   │  │    Redis      │  │   S3/Local    │               ││
│  │  │  (Primary DB) │  │  (Cache +     │  │  (Artifacts   │               ││
│  │  │               │  │   Queue)      │  │   Storage)    │               ││
│  │  └───────────────┘  └───────────────┘  └───────────────┘               ││
│  └─────────────────────────────────────────────────────────────────────────┘│
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────────────────┐│
│  │                      External Integrations                               ││
│  │  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐               ││
│  │  │   GitHub      │  │   GitLab      │  │  Slack/Teams  │               ││
│  │  │   Webhooks    │  │   Webhooks    │  │  Alerts       │               ││
│  │  └───────────────┘  └───────────────┘  └───────────────┘               ││
│  └─────────────────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 5. Delivery Plan (Phases)

### Phase 1: Foundation (Hours 0-12)

| Task | Description | Deliverable |
|------|-------------|-------------|
| 1.1 | Initialize Django project structure | `config/`, `apps/` directories |
| 1.2 | Set up database models | SecurityAudit, RiskReport, Project |
| 1.3 | Configure Django REST Framework | API setup with authentication |
| 1.4 | Set up PostgreSQL database | Database schema |
| 1.5 | Implement user authentication | JWT-based auth system |

### Phase 2: Core Analysis Engine (Hours 12-24)

| Task | Description | Deliverable |
|------|-------------|-------------|
| 2.1 | Build code analysis module | Static analysis with Bandit/Semgrep |
| 2.2 | Implement secret detection | Regex + pattern matching for secrets |
| 2.3 | Build PII scanner | Detection of emails, phones, SSNs, etc. |
| 2.4 | Integrate Claude API | AI-powered analysis engine |
| 2.5 | Implement risk scoring | Scoring algorithm and thresholds |

### Phase 3: GitHub Integration (Hours 24-36)

| Task | Description | Deliverable |
|------|-------------|-------------|
| 3.1 | Build webhook handler | GitHub webhook processor |
| 3.2 | Implement PR analysis | Automated PR scanning |
| 3.3 | Create GitHub status checks | PR status updates |
| 3.4 | Build comment system | Automated PR comments with findings |
| 3.5 | Set up background workers | Celery task queue |

### Phase 4: Frontend & Polish (Hours 36-48)

| Task | Description | Deliverable |
|------|-------------|-------------|
| 4.1 | Build React dashboard | Main UI for viewing audits |
| 4.2 | Create findings viewer | Detailed finding display |
| 4.3 | Implement remediation UI | Fix suggestions and guidance |
| 4.4 | Add project management | Project configuration UI |
| 4.5 | Final testing & demo prep | End-to-end testing |

---

## 6. Critical Risks & Mitigations

| Risk | Impact | Probability | Mitigation Strategy |
|------|--------|-------------|---------------------|
| **Claude API rate limits** | High | Medium | Implement request queuing, caching, and fallback to local analysis |
| **False positives in analysis** | Medium | High | Tune detection thresholds, provide manual override, learn from feedback |
| **GitHub webhook delays** | Medium | Medium | Implement retry logic, use GitHub Checks API for reliability |
| **Secret detection bypass** | High | Low | Multi-layer detection (regex + LLM), regular pattern updates |
| **Database performance** | Medium | Medium | Proper indexing, query optimization, connection pooling |
| **Security of stored secrets** | Critical | Low | Encrypt sensitive data at rest, use environment variables, never log secrets |
| **Scalability issues** | Medium | Low | Horizontal scaling with Celery workers, Redis clustering |

---

## 7. Architecture Readiness Verdict

### ✅ READY FOR MVP DEVELOPMENT

**Strengths:**
- Clear domain model with well-defined entities
- Modular architecture allowing incremental development
- Leverages proven technologies (Django, React, PostgreSQL)
- Extensible design for future enhancements
- Security-first approach aligned with .clauderules

**Areas Requiring Attention:**
- Claude API cost optimization for high-volume analysis
- Comprehensive test coverage for security-critical paths
- Detailed error handling and recovery mechanisms
- Monitoring and alerting for production deployment

**Technical Debt Considerations:**
- Initial MVP will use SQLite for simplicity (switch to PostgreSQL for production)
- Basic React frontend (enhance with advanced features post-MVP)
- Minimal authentication (expand to OAuth/SAML for enterprise)

**Recommendation:** Proceed with implementation. The architecture provides a solid foundation for a production-grade AI TrustOps platform that can scale from MVP to enterprise deployment.

---

## Appendix: Technology Stack Summary

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Backend** | Django 5.0 + DRF | REST API, business logic |
| **Frontend** | React 18 + TypeScript | Web dashboard |
| **Database** | PostgreSQL 15 | Primary data store |
| **Cache/Queue** | Redis 7 | Task queue, caching |
| **AI Engine** | Claude 3.5 Sonnet | Security analysis |
| **Static Analysis** | Bandit, Semgrep | Code vulnerability scanning |
| **Task Queue** | Celery 5 | Background processing |
| **Web Server** | Gunicorn + Nginx | Production deployment |
| **Containerization** | Docker + Docker Compose | Development & deployment |

---

*This architecture document serves as the blueprint for TrustRail AI development. All implementation decisions should align with this plan while maintaining flexibility for iterative improvements.*