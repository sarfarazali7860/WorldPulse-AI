# Architecture

```mermaid
flowchart TD
  UI[Streamlit dashboard] --> C[Coordinator Agent]
  C --> R[Research Agent]
  R --> G[GNews API]
  R --> F[RSS feeds]
  C --> K[Ranking Agent]
  C --> S[Summarization Agent]
  C --> V[Verification Agent]
  S --> M[Gemini service + retry]
  V --> M
  C --> D[(SQLite: saved articles, AI cache)]
```

## Data flow
1. **Research** returns `{articles, errors, notes}`. Each article has title, url, publisher, domain,
   description, content, image, published, category, country, story_id and coverage.
2. **Ranking** adds `score` and finds repeated topics.
3. **Summarization** returns validated JSON (`status: ai`) or `status: fallback`.
4. **Verification** extracts claims (Gemini call 1), picks evidence from other publishers (Python),
   asks how each item relates to each claim (call 2), then assigns labels (Python).
5. **Coordinator** orchestrates, catches agent failures, and caches successful results only.

## Verification rules
| Condition | Label |
|---|---|
| Any validated contradiction | Disputed |
| Two or more other publishers support | Supported |
| One supporter, or related coverage without confirmation | Insufficient Evidence |
| No independent related coverage | Unverified |

A model finding counts only if its quote appears in the named evidence item. Unknown source ids are dropped.
Same-publisher items and near-identical wire copies are not counted as independent. These checks confirm the
quote exists; they cannot confirm the model read its meaning correctly.

## Reliability
One retry layer (`utils/retry.py`; SDK retries off): 4 attempts, 2/4/8 s with jitter, 30 s maximum wait,
90 s budget for starting retries, 30 s request timeout. Retried: 429, 500, 502, 503, 504, timeouts, network
errors. Not retried: invalid key, permission, unknown model, bad request, daily quota.

## Caching
News: `st.cache_data`, 10 minutes (Refresh clears it). Summaries: SQLite, 24 h. Fact checks: SQLite, 6 h.
Keys include the article text and model. Briefing and Fact Check keep separate session state.
