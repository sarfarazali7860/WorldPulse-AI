# WorldPulse AI 🌍

A hackathon MVP for global news collection, AI summarization, and evidence-aware claim review.

## Features
- News headlines from GNews, with BBC/NPR RSS fallback.
- Gemini-powered short summaries and takeaways when a Gemini key is configured.
- Cautious claim extraction. Single-article analysis is always labelled **Unverified**; this prototype does not claim independent fact verification.
- Streamlit dashboard with Home, Latest News, AI Briefing, Fact Check, and About pages.

## Run locally
1. Use Python 3.10+.
2. Install dependencies: `pip install -r requirements.txt`
3. Set `GNEWS_API_KEY` and `GEMINI_API_KEY` as environment variables, or create `.env` from `.env.example` and load it in your shell. (For local `.env` auto-loading, add `from dotenv import load_dotenv; load_dotenv()` at the top of `app.py`.)
4. Run: `streamlit run app.py`

Without API keys, the app attempts RSS fallback and displays publisher descriptions rather than pretending they are AI summaries.

## Deploy on Streamlit Community Cloud
1. Push this repository to GitHub.
2. Open https://share.streamlit.io and connect GitHub.
3. Create app; select repository, branch `main`, and entrypoint `app.py`.
4. In Advanced settings / Secrets, add:

```toml
GNEWS_API_KEY = "your_gnews_key"
GEMINI_API_KEY = "your_gemini_key"
```
5. Deploy. Never commit real API keys or `.streamlit/secrets.toml`.

## Limitations
- News availability, freshness, country coverage, and quotas depend on the news provider.
- The MVP does not independently verify claims against multiple sources. Its status remains Unverified unless a future version adds a multi-source evidence retrieval workflow.
- Generated summaries are AI outputs and should be checked against original reporting.
