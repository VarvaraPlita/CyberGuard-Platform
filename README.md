# 🛡️ CyberGuard Platform

**AI-Powered Cybersecurity Detection and Threat Analysis Platform**

## Overview

CyberGuard is a cybersecurity platform that integrates Artificial Intelligence, Machine Learning, and Deep Learning techniques to support cybersecurity threat detection, classification, and analysis.

The platform combines a modular backend, trained machine learning models, and a web-based frontend to provide an integrated environment for security analysis.

## Key Features

- AI-powered threat classification
- Machine Learning and Deep Learning integration
- Natural Language Processing (NLP)
- TF-IDF feature extraction
- Logistic Regression classification
- RESTful API architecture
- Interactive web interface
- Modular and extensible architecture
- Interactive API documentation

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | JavaScript, Node.js |
| Machine Learning | Scikit-learn |
| Deep Learning Framework | TensorFlow |
| Natural Language Processing | TF-IDF |
| API Server | Uvicorn |
| API Documentation | Swagger / OpenAPI |
| Version Control | Git & GitHub |

## System Architecture

```mermaid
flowchart TD
    A[User Interface] --> B[Frontend]
    B --> C[FastAPI Backend]
    C --> D[Machine Learning Engine]
    C --> E[Deep Learning Engine]
    D --> F[Threat Classification]
    E --> F
    F --> C
    C --> B
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/USERNAME/cyberguard-platform.git
cd cyberguard-platform
```

### 2. Create a Python virtual environment

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

### 3. Install backend dependencies

```powershell
cd backend
python -m pip install -r requirements.txt
```

### 4. Start the backend server

```powershell
python -m uvicorn app.main:app --reload
```

Backend URL:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

### 5. Start the frontend

Open a separate terminal:

```bash
cd frontend
npm install
npm run dev
```

## Machine Learning

The platform integrates machine learning components for cybersecurity-related classification tasks, including:

- Logistic Regression
- TF-IDF Vectorization
- Text preprocessing
- Feature extraction
- Model inference

Model dependencies should remain consistent with the original training and serialization environment to ensure reliable predictions.

## Security Considerations

- Sensitive credentials must not be committed to the repository.
- Environment variables should be used for configuration secrets.
- Serialized machine learning models must originate from trusted sources.
- Dependencies should be version-pinned and regularly reviewed.
- Input validation and secure API communication should be enforced before production deployment.

## Development Roadmap

- [ ] Advanced threat intelligence integration
- [ ] Explainable Artificial Intelligence (XAI)
- [ ] Real-time threat detection
- [ ] Security dashboard and analytics
- [ ] Automated risk scoring
- [ ] Docker containerization
- [ ] SIEM integration
- [ ] Automated security testing
- [ ] CI/CD pipeline
- [ ] Model performance monitoring

## Project Status

Under active development.

## Disclaimer

This project is intended for educational, research, and defensive cybersecurity purposes. It should not be considered a replacement for production-grade security controls or professional security assessments.



---

## 📸 Application Screenshots

### Security Dashboard
![Dashboard](screenshots/dashboard.png)

### AI Phishing Detection

**Phishing Detection**
![Phishing Detector](screenshots/phishing-detector.png)

**Legitimate Email Detection**
![Legitimate Email](screenshots/phishing-legitimate.png)

### Email Breach Checker
![Email Breach Checker](screenshots/email-breach-checker.png)

### URL Sandbox Analysis

**Single URL Analysis**
![URL Analysis](screenshots/url-sandbox.png)

**Batch URL Analysis**
![Batch Analysis](screenshots/url-sandbox-batch.png)

### Generative AI Threat Analyzer
![Threat Analyzer](screenshots/threat-analyzer.png)

### User Authentication

| Login | Registration |
|---|---|
| ![Login](screenshots/login.png) | ![Register](screenshots/register.png) |

### User Interface Customization

| Accent Color | Theme Settings |
|---|---|
| ![Accent](screenshots/settings-accent.png) | ![Theme](screenshots/settings-theme.png) |
