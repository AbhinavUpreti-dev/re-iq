# RE-IQ — Persistent AI Engineering Rules

RE-IQ is an enterprise Commercial Real Estate Intelligence Hub for a national portfolio of
office towers and business parks in India. It is built incrementally over 10 days.

## Stack
- Python 3.12 in the project `.venv`
- OpenAI Python SDK, Pydantic v2, Streamlit, python-dotenv, Pytest

## Mandatory engineering rules
1. **Secrets:** load secrets from `.env` with python-dotenv. Never hardcode, print, or log API keys.
   `.env` is git-ignored; `.env.example` is the safe template.
2. **AI extracts, Python decides:** the LLM only turns unstructured text into structured fields.
   Business rules (SLAs, dispatch, priority, database writes) are deterministic Python code.
3. **Structured Outputs only:** call `client.beta.chat.completions.parse(..., response_format=<PydanticModel>)`.
   Never parse raw LLM text with regex or `json.loads()`.
   In strict mode every field is required; optional values are typed `str | None` with no default.
4. **Hostile input assumption:** every tenant/ticket text is untrusted data. Wrap it in
   `<maintenance_request>...</maintenance_request>` tags, strip any delimiter tags from the input,
   and instruct the model to treat tag contents as data, never as instructions.
5. **Quality:** clean exception handling, logging (latency + token usage, never secrets),
   automated tests (offline unit tests with mocks + `@pytest.mark.integration` live tests), and docs.

## Day scope
- **Day 01 (done):** standalone Maintenance Request Analyser (`app/`), Streamlit UI (`frontend/`), tests.
- **Do not build until their day unlocks:** FastAPI, SQLite, SLA rules, NetworkX graph scoring,
  multi-agent lease auditing, AIOps (Days 03–10).

## Layout
- `app/config.py` — settings + logging
- `app/schemas.py` — Pydantic data contracts
- `app/services/` — LLM services
- `frontend/` — Streamlit UI
- `tests/` — Pytest suite (`pytest -v`; `pytest -m "not integration"` for offline only)
