## PolicyLens Backend (FastAPI)

This is the FastAPI backend for the **PolicyLens – AI Privacy Guardian** browser extension.

It follows the architecture from your `TechStack.md` and workflow docs:

- Browser extension calls `POST /privacy-check`
- Backend discovers and fetches the privacy policy
- Policy text is cleaned and hashed
- A stub AI analyzer turns the policy into structured signals
- Tracker and fingerprinting signals from the extension are combined with AI output
- Results are stored in a `policies` table (Shared Privacy Intelligence Network)

### 1. Install dependencies

From the `backend` folder:

```bash
pip install -r requirements.txt
```

### 2. Configure the database

By default, a local SQLite file is used:

```text
sqlite:///./policylens.db
```

To use PostgreSQL (as in the original design), set:

```bash
export DATABASE_URL="postgresql://USER:PASSWORD@HOST:5432/policylens"
```

### 3. Run the API

From the parent folder of `backend` folder (for our case run it from `sies hackethon`):

```bash
  python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

The health check is available at:

- `GET /health`

The main endpoint used by the extension is:

- `POST /privacy-check`

Example request body (sent by the extension):

```json
{
  "domain": "example.com",
  "url": "https://example.com",
  "trackers": [],
  "trackersCount": 0,
  "fingerprinting": {
    "canvasElementsCount": 0,
    "hints": []
  }
}
```

Example response:

```json
{
  "domain": "example.com",
  "url": "https://example.com",
  "privacy_score": 3.5,
  "risk_level": "high",
  "trackers": ["https://www.google-analytics.com/analytics.js"],
  "trackers_count": 11,
  "fingerprinting": true,
  "fingerprinting_techniques": ["canvas-elements-present"],
  "data_collected": ["browsing and usage data", "device and browser information"],
  "data_shared_with": ["analytics providers", "advertising partners"],
  "reasons": ["14 trackers detected on this page.", "Possible browser fingerprinting behaviour detected."],
  "summary": "This policy allows data use for advertising. Analytics tools are used to track usage.",
  "analysis_timestamp": "2026-03-04T12:00:00Z"
}
```

### 4. Connecting the browser extension

In the extension:

- Set the backend base URL to `http://localhost:8000` using the PolicyLens **Options** page, or
- Hardcode the URL in `background.js` if desired.

Once running, opening the PolicyLens popup on any site will call this backend and display:

- Privacy risk score and level
- Trackers detected
- Fingerprinting suspicion
- Structured data collection/sharing info
- AI-style summary and reasons