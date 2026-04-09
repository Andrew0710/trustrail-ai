# 🛡️ TrustRail AI: Enterprise Security Analysis Platform

**TrustRail AI** — це API-first DevSecOps платформа на базі ШІ (Claude 3.5 Sonnet), створена для автоматизованого аудиту безпеки коду та корпоративних промптів у режимі реального часу.

Наш продукт розроблений спеціально для B2B-сегменту (сервісних ІТ-компаній). Він інтегрується безпосередньо в CI/CD пайплайни, запобігаючи витоку конфіденційних даних (PII), API-ключів та блокуючи логічні вразливості до того, як код потрапить у продакшн.

## ✨ Ключові можливості (Features)

## 🚧 Обмеження MVP та Roadmap (What's Next)

Оскільки цей продукт був створений в умовах жорсткого таймінгу ідеатону, ми чітко розставили пріоритети. 

* **Code & Secrets Scanning (Stable):** Детекція хардкод-ключів, паролів та ін'єкцій у коді працює стабільно і є нашим основним фокусом.
* **Semantic Prompt Analysis (Beta):** Аналіз текстових промптів на предмет маніпуляцій (Prompt Injections / Jailbreaks) наразі працює в базовому режимі. Сучасні LLM мають власні складні фільтри, тому розпізнавання "соціальної інженерії" вимагає окремої моделі-класифікатора (наприклад, інтеграції з Llama Guard). Це наш **головний пріоритет для наступного спринту**.

* 🤖 **Семантичний ШІ-аналіз:** Використовує Claude 3.5 для розуміння контексту вразливостей, а не простого пошуку за RegEx (знаходить SQLi, XSS, Path Traversal).
* 🔐 **Token-Based B2B API:** Захищені ендпоінти з Bearer Token авторизацією для безпечної інтеграції з корпоративними системами (GitHub Actions, Jenkins).
* 📊 **Audit History (SecOps):** Усі перевірки логуються в базі даних із збереженням `Risk Score` для звітності відділу безпеки та відповідності GDPR/NDA.
* ⚡ **Omni-Language:** Підтримує аналіз Python, JavaScript, Bash, конфігураційних файлів та текстових промптів.

## 🛠 Технічний стек

* **Backend:** Python, Django, Django REST Framework.
* **Frontend:** React, Tailwind CSS.
* **AI Engine:** Anthropic Claude 3.5 Sonnet API.
* **Database:** SQLite (розширюється до PostgreSQL для продакшену).
* **Integration:** bash-скрипти для автоматизації тестів.

## 🚀 Швидкий старт (Quick Start)

### 1. Запуск Backend-сервера
```bash
# Створення та активація віртуального середовища
python3 -m venv venv
source venv/bin/activate  # Для Mac/Linux

# Встановлення залежностей
pip install -r requirements.txt

# Застосування міграцій бази даних
python manage.py migrate

# Запуск локального сервера
python manage.py runserver
# TrustRail AI

cd frontend
npm install
npm start
chmod +x demo_test.sh
./demo_test.sh

**AI-Powered Security Analysis Platform for AI-Assisted Development**

## Overview

TrustRail AI is an AI TrustOps platform that reviews AI-generated code, prompts, agent actions, and communication flows for security vulnerabilities, compliance issues, policy violations, secrets exposure, and PII leakage before merge, deploy, or send.

## Key Features

- **Multi-Source Analysis**: Scan code, prompts, commits, and agent actions
- **Secret Detection**: Identify hardcoded API keys, passwords, tokens, and credentials
- **PII Detection**: Find exposed emails, phone numbers, SSNs, and credit cards
- **Code Vulnerability Analysis**: Detect SQL injection, command injection, and other security issues
- **AI-Powered Analysis**: Leverage Claude 3.5 Sonnet for advanced security analysis
- **Risk Scoring**: Comprehensive risk assessment with 0-10 scoring
- **Remediation Guidance**: Actionable suggestions for fixing identified issues
- **API-First Design**: Easy integration with CI/CD pipelines and development workflows

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+ (for frontend)
- SQLite (included)

### Installation

1. **Clone the repository**
   ```bash
   cd my_sigma_app
   ```

2. **Set up Python environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Run migrations**
   ```bash
   python manage.py migrate
   ```

4. **Start the Django server**
   ```bash
   python manage.py runserver 0.0.0.0:8000
   ```

5. **Set up frontend (optional)**
   ```bash
   cd frontend
   npm install
   npm start
   ```

### Configuration

Create a `.env` file in the project root:

```env
# Django Settings
DJANGO_SECRET_KEY=your-secret-key-here
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

# Claude API (optional)
CLAUDE_API_KEY=your-claude-api-key
CLAUDE_MODEL=claude-3-5-sonnet-20241022

# TrustRail Settings
TRUSTRAIL_ANALYSIS_TIMEOUT=300
TRUSTRAIL_MAX_FILE_SIZE=1048576
TRUSTRAIL_RISK_THRESHOLD=7.0
```

## API Usage

### Health Check
```bash
curl http://localhost:8000/api/health/
```

### Scan Code/Prompt
```bash
curl -X POST http://localhost:8000/api/scan/ \
  -H "Content-Type: application/json" \
  -d '{
    "content": "your code or prompt here",
    "source_type": "prompt"
  }'
```

### Quick Scan
```bash
curl -X POST http://localhost:8000/api/quick-scan/ \
  -H "Content-Type: application/json" \
  -d '{"content": "your content here"}'
```

### Get Audit Results
```bash
curl http://localhost:8000/api/audit/{audit-id}/
```

## Example: Detecting Security Issues

```bash
curl -X POST http://localhost:8000/api/scan/ \
  -H "Content-Type: application/json" \
  -d '{
    "content": "api_key = \"sk-1234567890abcdefghijklmnopqrstuvwxyz\"\npassword = \"secret123\"\nemail = \"john.doe@example.com\"\nssn = \"123-45-6789\"\nquery = f\"SELECT * FROM users WHERE id = {user_id}\""
  }'
```

**Response:**
```json
{
  "audit_id": "8346e4ba-096e-4757-abff-2ba5b30c4be6",
  "risk_score": 6.1,
  "status": "completed",
  "total_findings": 3,
  "findings_by_category": {
    "secrets": 1,
    "pii": 2
  },
  "findings_by_severity": {
    "medium": 2,
    "high": 1
  },
  "detailed_findings": [
    {
      "type": "pii_exposure",
      "title": "PII Exposure: Email",
      "description": "Potential email exposure detected",
      "severity": "medium",
      "location": "Line 3",
      "confidence": 0.9,
      "evidence": "john.doe@example.com"
    },
    {
      "type": "hardcoded_secret",
      "title": "Hardcoded Password",
      "description": "Potential hardcoded password detected",
      "severity": "medium",
      "location": "Line 2",
      "confidence": 0.8,
      "evidence": "password = \"secret123\""
    },
    {
      "type": "pii_exposure",
      "title": "PII Exposure: Ssn",
      "description": "Potential ssn exposure detected",
      "severity": "high",
      "location": "Line 4",
      "confidence": 0.9,
      "evidence": "123-45-6789"
    }
  ]
}
```

## Architecture

### Backend (Django)
- **Django 6.0**: Modern, secure web framework
- **Django REST Framework**: Powerful API toolkit
- **SQLite**: Lightweight database (development)
- **Celery**: Async task processing (for production)

### Frontend (React)
- **React 18**: Modern UI library
- **Tailwind CSS**: Utility-first CSS framework
- **Axios**: HTTP client
- **Heroicons**: Beautiful hand-crafted icons

### Analysis Engine
- **Pattern Matching**: Regex-based detection for secrets and PII
- **Code Analysis**: Static analysis for common vulnerabilities
- **AI Analysis**: Claude 3.5 Sonnet for advanced threat detection

## Security Features

### Detection Capabilities
1. **Secrets Detection**
   - API keys (generic, AWS, GitHub, Slack)
   - Passwords and tokens
   - Private keys
   - Database connection strings

2. **PII Detection**
   - Email addresses
   - Phone numbers
   - Social Security Numbers
   - Credit card numbers
   - IP addresses

3. **Code Vulnerabilities**
   - SQL injection patterns
   - Command injection risks
   - Hardcoded credentials
   - Insecure configurations

4. **AI-Powered Analysis**
   - Context-aware security review
   - Policy violation detection
   - Compliance checking
   - Advanced threat identification

### Risk Scoring
- **0-2**: Safe (Green)
- **2-4**: Low Risk (Blue)
- **4-6**: Medium Risk (Yellow)
- **6-8**: High Risk (Orange)
- **8-10**: Critical Risk (Red)

## Project Structure

```
my_sigma_app/
├── apps/
│   ├── core/           # Core models and utilities
│   ├── audit/          # Security audit engine
│   └── integrations/   # GitHub/GitLab integrations
├── config/             # Django configuration
├── frontend/           # React frontend
├── requirements.txt    # Python dependencies
├── manage.py          # Django management
└── README.md          # This file
```

## Development

### Running Tests
```bash
python manage.py test
```

### Code Formatting
```bash
black .
flake8
```

### Database Management
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

## Deployment

### Production Settings
1. Set `DJANGO_DEBUG=False`
2. Configure proper database (PostgreSQL recommended)
3. Set up Redis for Celery
4. Configure proper secret key
5. Enable HTTPS
6. Set up proper CORS origins

### Docker Deployment
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
```

## Roadmap

### Phase 1 (MVP) ✅
- [x] Core analysis engine
- [x] Secret and PII detection
- [x] Basic API endpoints
- [x] React dashboard

### Phase 2 (Post-MVP)
- [ ] GitHub/GitLab integration
- [ ] CI/CD pipeline integration
- [ ] Advanced AI analysis
- [ ] Team collaboration features
- [ ] Compliance reporting
- [ ] Custom policy engine

### Phase 3 (Enterprise)
- [ ] SSO integration
- [ ] Advanced analytics
- [ ] Multi-tenant support
- [ ] API rate limiting
- [ ] Audit logging
- [ ] Custom integrations

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- GitHub Issues: [Create an issue]
- Email: support@trustrail.ai

---

**TrustRail AI** - Securing AI adoption in enterprise environments