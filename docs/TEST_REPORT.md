# Test report (17 December 2026)
Environment: Linux, Python 3.13, Streamlit 1.68, google-genai 3.11.1. Command: `python -m pytest` → 65 passed.

| # | Item | How checked |
|---|---|---|
| 1 | Startup | Automated (AppTest) and a local `streamlit run` |
| 2–6 | Collection, search, category, country, duplicates | Mocked tests |
| 7–8 | Gemini connection and summary | **Mocked only. No real key was used.** |
| 9–10 | 503 retry, 429 handling | Mocked tests |
| 11 | Publisher fallback | Automated and viewed in the running app |
| 12–13 | Claims and verification rules | Mocked model replies |
| 14–15 | Saved articles, persistence | Automated |
| 16–17 | Navigation, state isolation | Automated |
| 18 | Missing API key | Automated and viewed in the running app |
| 19 | Deployment readiness | Files prepared; **not deployed** |

## Still to check with real keys and internet
- [ ] RSS feed addresses return items (the build environment blocked news sites)
- [ ] GNews results for your key, category and country
- [ ] A real Gemini summary and fact check with the chosen model
- [ ] Deployed app on Streamlit Community Cloud, on a phone and a computer
