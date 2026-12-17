# 🌍 WorldPulse AI 2.0
### Understand the World. Intelligently.

A multi-agent news intelligence dashboard built with Streamlit, Google Gemini, GNews and RSS for the
**Pak Angels Generative & Agentic AI Hackathon – Cohort 12**.

## Features
- News from GNews and publisher RSS feeds, with duplicate removal and story grouping
- Nine categories, country selection, keyword search, publisher filter, sorting
- Gemini summaries with exactly three takeaways, or a labelled **Publisher Description** fallback
- Claim-level fact check with quotes and source links: Supported, Disputed, Insufficient Evidence, Unverified
- Trending topics within the collected articles, saved articles (SQLite)

## Quick start
Requires Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # Windows: copy .env.example .env
streamlit run app.py
```

## Settings

| Name | Required | Without it |
|---|---|---|
| `GEMINI_API_KEY` | For AI features | Publisher descriptions are shown; no claim assessment |
| `GEMINI_MODEL` | No | Uses `gemini-3.8-flash` |
| `GNEWS_API_KEY` | No | RSS only; several countries have no national feed |

Get keys from [Google AI Studio](https://aistudio.google.com/apikey) and [gnews.io](https://gnews.io/register).
Model names change over time: check the [models page](https://ai.google.dev/gemini-api/docs/models) and
change `GEMINI_MODEL` without editing code.

GNews free plan (per its documentation in December 2026): 12-hour delay, up to 10 articles per request,
truncated content.

## Upload to GitHub
Create an empty **public** repository on github.com, then from this folder:

```bash
git init
git add .
git status        # confirm .env and secrets.toml are NOT listed
git commit -m "WorldPulse AI 2.0"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/WorldPulse-AI.git
git push -u origin main
```
Without Git, use **Add file → Upload files** on GitHub. Include the `.streamlit/config.toml` file (it sets the
dark theme) and never upload `.env`.

## Deploy on Streamlit Community Cloud
1. Sign in at [share.streamlit.io](https://share.streamlit.io) with GitHub.
2. Click **Create app**, choose the repository, branch `main`, main file `app.py`.
3. Under **Advanced settings → Secrets**, paste:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
GEMINI_MODEL = "gemini-3.8-flash"
GNEWS_API_KEY = "YOUR_GNEWS_API_KEY"
```
4. Click **Deploy** and copy the app link for your submission.

## Tests
```bash
pip install -r requirements-dev.txt
python -m pytest
```
Tests use mocks and fictional data: no network, no keys, no cost. See `docs/TEST_REPORT.md`.

## Project layout
`app.py` (pages) · `config.py` · `agents/` · `services/` · `database/` · `components/` · `utils/` · `tests/` · `docs/`

## Limitations
Analysis uses headlines and short supplied text, not full articles. Labels are AI-assisted and are not a
guarantee of truth. See `docs/PRD.md`.
