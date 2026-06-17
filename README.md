# 🛡️ PolicyLens - AI Privacy Guardian

PolicyLens is an AI-powered Chrome Extension that helps users understand how websites collect, use, and share their personal data.

Instead of forcing users to read lengthy privacy policies, PolicyLens automatically discovers privacy policies, extracts relevant information, analyzes them using Google's Gemini AI, detects trackers and browser fingerprinting techniques, and provides a simple privacy risk score.

---

## Features

### AI Privacy Policy Analysis

* Automatically locates website privacy policies
* Extracts policy content from webpages
* Uses Gemini AI to generate human-readable summaries
* Identifies:

  * Data collected
  * Data sharing practices
  * User rights
  * Privacy concerns

### Tracker Detection

* Detects third-party trackers present on webpages
* Maps tracking domains to company names
* Identifies advertising, analytics, and social media trackers

### Fingerprinting Detection

Detects browser fingerprinting techniques such as:

* WebGL fingerprinting
* Canvas fingerprinting indicators
* Browser enumeration APIs

### Privacy Risk Scoring

Provides a privacy score between **0–10** based on:

* Data collection practices
* Third-party sharing
* Tracking behavior
* Fingerprinting activity

### Privacy Compliance Analysis (Planned)

Compare:

* What websites claim in their privacy policies
* What trackers and behaviors are actually observed

Detect potential privacy inconsistencies.

### Domain-Based Caching

* Stores previous analyses
* Reduces repeated AI API calls
* Improves response speed

---

## Architecture

```text
Chrome Extension
       │
       ▼
FastAPI Backend
       │
       ├── Privacy Policy Finder
       ├── Policy Extractor
       ├── Tracker Analyzer
       ├── Fingerprint Detector
       └── Gemini AI Analyzer
                │
                ▼
          Privacy Report
```

---

## Tech Stack

### Frontend

* HTML
* CSS
* JavaScript
* Chrome Extension Manifest V3

### Backend

* Python
* FastAPI
* Uvicorn
* HTTPX
* BeautifulSoup4
* Trafilatura

### Database

* PostgreSQL

### AI

* Google Gemini API

---

## Example Output

### Privacy Score

```text
Privacy Risk: HIGH
2.5 / 10
```

### Data Collected

```text
- Email Address
- IP Address
- Device Information
- Cookies
- Usage Analytics
```

### Shared With

```text
- Google Analytics
- Advertising Partners
- Social Media Platforms
```

### AI Summary

```text
This website collects personal and technical information
to provide services, improve performance, and serve
personalized advertisements.
```

---

## Installation

### Clone Repository

```bash
git clone https://github.com/shivsom/Policy_Lens.git
cd policylens
```

### Create Virtual Environment

```bash
python -m venv env
```

### Activate Environment

Windows:

```bash
env\Scripts\activate
```

Linux/Mac:

```bash
source env/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Configure Gemini API

Set environment variable:

Windows:

```bash
set GEMINI_API_KEY=YOUR_API_KEY
```

Linux/Mac:

```bash
export GEMINI_API_KEY=YOUR_API_KEY
```

Optional:

```bash
set GEMINI_MODEL=gemini-2.5-flash
```

---

## Run Backend

```bash
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Backend:

```text
http://127.0.0.1:8000
```

---

## Load Chrome Extension

1. Open Chrome
2. Go to:
   chrome://extensions
3. Enable Developer Mode
4. Click "Load unpacked"
5. Select the extension folder

---

## Future Roadmap

* Privacy Policy vs Actual Behavior Verification
* Advanced Tracker Classification
* Firefox Extension Support
* Privacy Trend Dashboard
* Organization Privacy Audits
* GDPR/CCPA Compliance Checker
* User Privacy Recommendations
* SaaS Version

---

##  Problem Solved

Most users never read privacy policies because they are:

* Long
* Complex
* Written in legal language

PolicyLens transforms privacy policies into clear, actionable insights and helps users understand how their data is handled while browsing.

---

##  Author

**Soham Patil**



