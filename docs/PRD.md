# WorldPulse AI 2.0 — Product Requirements Document
Pak Angels Generative & Agentic AI Hackathon, Cohort 12 · December 2026

## 1. Executive summary
WorldPulse AI is a web dashboard that collects current news, summarises it with Google Gemini, and compares
claims across publishers while stating how weak or strong the evidence is.

## 2. Project overview
A Python and Streamlit application with five agents (Research, Summarization, Verification, Ranking,
Coordinator), GNews and RSS collection, and SQLite storage.

## 3. Problem statement
Following world events means reading many sites. Stories repeat, context is missing, and readers cannot
easily tell whether a claim is reported by one outlet or several.

## 4. Objectives
- Give a clear overview of current stories in one place.
- Explain an article in under a minute of reading.
- Show the evidence behind every assessment label.
- Keep working when an AI or news service fails.

## 5. Target users
Students, professionals with limited time, journalists doing a first pass, and readers who want plain
language explanations.

## 6. Functional requirements
| ID | Requirement |
|---|---|
| F1 | Collect news from GNews and RSS; normalise and de-duplicate |
| F2 | Filter by category, country, publisher and keyword; sort by relevance or date |
| F3 | Summary of 2–3 sentences, three takeaways, entities, limitations |
| F4 | Labelled publisher-description fallback when AI is unavailable |
| F5 | Claim extraction and four-level evidence labels with quotes and links |
| F6 | Topics repeated within collected articles |
| F7 | Save, remove and reopen articles with their summaries |
| F8 | Seven-page dark dashboard with status indicators |

## 7. Non-functional requirements
- **Reliability:** one failing source or AI call must not stop the app.
- **Performance:** news cached 10 minutes; AI results cached; no AI call without a user action.
- **Usability:** layout adapts to phone, tablet and desktop.
- **Security:** see section 12. **Maintainability:** small modules with automated tests.

## 8. System architecture
See `ARCHITECTURE.md`: dashboard → Coordinator → agents → Gemini, GNews, RSS and SQLite.

## 9. Agent responsibilities
| Agent | Input | Output |
|---|---|---|
| Research | Category, country, query | De-duplicated, grouped articles |
| Summarization | One article | Validated summary or fallback |
| Verification | Article and other publishers' reports | Claims, evidence, labels |
| Ranking | Articles | Heuristic scores, topics |
| Coordinator | User request | Orchestrated, cached result |

## 10. Technology stack
Python, Streamlit, custom CSS, google-genai, Requests, feedparser, Pandas, python-dotenv, SQLite, GitHub,
Streamlit Community Cloud.

## 11. API requirements
- **Gemini API:** key and a supported model (default `gemini-3.8-flash`). One call per summary, up to two
  per fact check, plus retries for temporary errors.
- **GNews API (optional):** key. Free plan is delayed 12 hours and returns truncated content.
- **RSS:** no key. Only headlines and short descriptions are used, with links to the publisher.

## 12. Security considerations
Keys only in Secrets, environment or `.env` (git-ignored); keys never logged; external URLs validated;
publisher text HTML- and Markdown-escaped; article text passed to the model as delimited data with a
no-follow-instructions rule and a fixed response schema; no accounts or personal data.
Prompt injection cannot be ruled out. Visitors to a public deployment share the owner's API quota.

## 13. Testing strategy
Automated pytest suite with mocked services, including retry behaviour and Streamlit page tests; manual
checks with real keys before submission. See `TEST_REPORT.md`.

## 14. Deployment strategy
Public GitHub repository → Streamlit Community Cloud, main file `app.py`, secrets set in the dashboard.

## 15. Limitations
- Full article text is not analysed.
- Agreement between publishers is not proof; they may share one source.
- Evidence matching uses shared words, so differently worded or non-English coverage can be missed.
- English news only. Some country and category pairs need a GNews key.
- SQLite on free hosting is temporary; saved lists are identified only by the page address.
- Ranking is a heuristic.

## 16. Future enhancements
Urdu and other languages, semantic evidence matching, primary-source search, user accounts with a hosted
database, email briefings, source-diversity indicators.

## 17. Estimated project costs
| Item | Prototype | If scaled |
|---|---|---|
| Streamlit Community Cloud | $0 | Paid hosting |
| Gemini API | $0 within free-tier limits | Per token, see Google's pricing page |
| GNews API | $0 within free plan (check its usage terms) | Paid plan, see gnews.io |
| GitHub public repository | $0 | $0 |

Pricing and limits change; confirm on the providers' pages before relying on them.
