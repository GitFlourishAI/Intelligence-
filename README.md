# Equity Catalyst Intelligence — MVP

A lean, source-first catalyst research workspace for Hong Kong-listed stocks on an investor's watchlists.

## Research philosophy
Process public information without ticker bias: source → objective event → entity-neutral financial implication → event deduplication → watchlist company mapping → qualitative 10%+ / 3–6 month gate. The threshold is **not** a statistically validated forecast, price target, probability, or guaranteed return.

## Features
- Add/remove watchlist companies.
- Add public source URLs or paste source text.
- Preserve publisher, URL, publication date, retrieval time and source text.
- Optional OpenAI-compatible API integration (OpenAI or DeepSeek).
- Manual mode without an API key.
- Qualified opportunities, rejected/indeterminate research log, report detail and monitoring notes.
- SQLite by default; PostgreSQL via `DATABASE_URL`.

## Not included
No paid feeds, live market prices, trading, DCF, technical indicators, quantitative forecasting, portfolio optimisation, or multi-tenant authentication.

## Run locally
Requires Python 3.11+.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000

Windows PowerShell alternative: `Copy-Item .env.example .env`.

## AI configuration
OpenAI:
```env
LLM_PROVIDER=openai
LLM_API_KEY=your_key
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4.1-mini
```
DeepSeek:
```env
LLM_PROVIDER=deepseek
LLM_API_KEY=your_key
LLM_BASE_URL=https://api.deepseek.com
LLM_MODEL=deepseek-chat
```
Use Replit Secrets or another secret manager for deployed environments. Never commit `.env` or paste API keys into chat. Verify provider model names and API compatibility.

Without these settings, source intake works but AI analysis is disabled and the UI says so.

## Database
Default: `sqlite:///./catalyst_intelligence.db`

PostgreSQL example:
`postgresql+psycopg://USER:PASSWORD@HOST:5432/DBNAME`

## Operating workflow
1. Add companies in Watchlists.
2. Add an official/public source URL or paste source text.
3. Process the source.
4. Inspect qualified opportunities and retained research assessments.
5. Review source evidence, counterarguments and uncertainty.
6. Record monitoring changes manually.

## Security and data-use limitations
This is a **single-user local MVP**, not a hardened SaaS. No authentication or tenant isolation is included. Keep it on localhost or behind trusted access controls. Do not publish publicly before adding authentication, authorization, CSRF protection, rate limiting, backups and a security review.

URL ingestion supports ordinary public HTML/text URLs only. It does not bypass logins, paywalls, robots rules or access controls. Respect source terms and copyright; prefer official issuer, exchange and government sources. Do not redistribute documents without permission.

## Tests
`pytest`

## Known MVP limitations
PDF extraction, robust source-specific adapters, persistent event clusters, cross-source evidence aggregation, async task queues, strict schema validation and outbound notifications are future work. Review all AI-generated analysis against original sources.
