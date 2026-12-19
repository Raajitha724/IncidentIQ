# IncidentIQ — Memory-Powered Incident Response Agent

A runnable hackathon MVP for diagnosing software incidents and learning from verified past resolutions.

## Run on Windows
1. Extract the ZIP and open PowerShell in `IncidentIQ_Project`.
2. Run:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   Copy-Item .env.example .env
   uvicorn app.main:app --reload
   ```
3. Visit http://127.0.0.1:8000

## Run on macOS/Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

## Demo
1. Click **Load demo history**.
2. Investigate the prefilled payment API connection timeout.
3. Show how the agent finds the earlier connection-pool incident and surfaces its verified resolution.
4. Save another resolved incident under **Teach the agent**.
5. Run a related investigation to show the new history is used.

## Integrations
- **SQLite** is the out-of-the-box local history store.
- **Groq** is optional. Add `GROQ_API_KEY` to `.env`; model is controlled by `GROQ_MODEL`.
- **Hindsight** is the required hackathon memory layer. The adapter is in `app/memory.py`. Configure `HINDSIGHT_BASE_URL`, `HINDSIGHT_API_KEY`, and `HINDSIGHT_BANK_ID` from your Hindsight deployment. Verify the HTTP retain/recall endpoint paths and payload fields against the current official documentation for your specific Hindsight version before relying on it in judging. Until configured and verified, this app runs in DEMO mode with SQLite keyword recall; it must not be represented as live Hindsight memory.

## Safety
The agent only recommends diagnostics; it never runs commands or changes production systems. Redact secrets and personal/customer data from logs before sending them to an external LLM. This is a hackathon prototype, not a production incident-management system.

## API
`GET /api/health`, `GET /api/incidents`, `POST /api/incidents`, `POST /api/analyze`.
