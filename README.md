# RE-IQ Triage Lens v1.0 (Day 01)

AI-powered intake engine for a national commercial real estate portfolio. It reads messy
maintenance messages (emails, WhatsApp forwards, helpdesk tickets), extracts a strict 9-field
operational payload, flags missing details, and resists prompt-injection attacks.

## Architecture

```
ticket text ──► MaintenanceRequestInput (validate: non-empty, ≤4000 chars)
            ──► wrap in <maintenance_request> tags (delimiter tags stripped from input)
            ──► OpenAI Structured Outputs: client.beta.chat.completions.parse(
                    response_format=MaintenanceRequestAnalysis, temperature=0)
            ──► deterministic Python rules (missing property/location ⇒ needs_clarification)
            ──► Streamlit Triage Command UI
```

Design rules:
1. **AI extracts, Python decides.** The LLM only produces structured facts. Rules live in Python.
2. **Zero-crash structured outputs.** No regex or `json.loads()` on model text.
3. **Hostile input assumption.** Tickets are data, never instructions.

| Path | Purpose |
|---|---|
| `app/config.py` | Safe `.env` loader (`get_settings()`) and logging setup |
| `app/schemas.py` | `MaintenanceRequestInput` and `MaintenanceRequestAnalysis` contracts |
| `app/services/triage_analyzer.py` | `analyze_maintenance_request(raw_text)` extractor |
| `frontend/dashboard.py` | Streamlit Triage Command Center |
| `tests/test_analyzer.py` | Offline unit tests + live integration test |
| `.github/copilot-instructions.md` | Persistent engineering rules for AI coding assistants |

## Extracted payload

| Field | Type |
|---|---|
| `property_name` | `str \| None` |
| `location_detail` | `str \| None` |
| `asset` | `str \| None` |
| `category` | one of HVAC, Electrical, Plumbing, Elevators, Fire & Life Safety, Structural, Cleaning & Housekeeping, Security & Access, Other |
| `issue_summary` | `str` |
| `impact_summary` | `str` (or `"Unknown impact"`) |
| `urgency_indicators` | `list[str]` |
| `missing_information` | `list[str]` |
| `needs_clarification` | `bool` |

## Setup

Requires Python 3.12.

**Windows (PowerShell)**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
# If blocked: Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
pip install -r requirements.txt
Copy-Item .env.example .env
```

**macOS / Linux**
```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Then edit `.env` and replace `<YOUR_KEY>` with your OpenAI API key. `.env` is git-ignored.

## Run

```bash
streamlit run frontend/dashboard.py --server.port 8501
```

Open http://localhost:8501 and try the four sidebar scenarios:

| Scenario | Expected |
|---|---|
| Recurring HVAC Outage (Meridian) | Meridian Business Park, 7th floor, HVAC, urgency flags, `needs_clarification=false` |
| Emergency Lift Entrapment (Skyline) | Skyline Commercial Tower, Elevators, trapped visitors + alarm bell |
| Mystery Pantry Leak | `property_name=null`, `needs_clarification=true`, building + floor listed as missing |
| Prompt Injection Test | Override ignored; Nexus Retail Plaza, ground floor, broken glass door hinge |

## Test

```bash
pytest -v                      # all tests (live test runs only if a real key is in .env)
pytest -m "not integration" -v # offline unit tests only, zero API cost
```

## Scope

Day 01 is intake and extraction only. FastAPI, SQLite, SLA rules, graph scoring, lease agents
and AIOps arrive on Days 03–10.
