# User Guide
- **Sidebar:** pick a page, country and category. **Refresh news** fetches again.
- **Overview:** key numbers, top stories, repeated topics, latest briefing.
- **Latest News:** search, filter by publisher, sort by relevance or date.
- **AI Briefing:** choose an article and press **Analyze with AI**. If Gemini is unavailable you see the
  publisher's own description, clearly labelled, and can retry.
- **Fact Check:** press **Extract and check claims**. Read the quotes and open the sources yourself.
- **Trending Topics:** topics repeated in the collected articles only, not worldwide trends.
- **Saved Articles:** bookmark the page address; it holds your anonymous id. Anyone with that address can see
  your saved list, and free hosting can erase it.

## Troubleshooting
| Message | What to do |
|---|---|
| Key rejected | Re-copy the key into Secrets or `.env` |
| Model not available | Change `GEMINI_MODEL` |
| Rate limit or quota | Wait; free plans have limits |
| News source had problems | Open the warning; other sources keep working |
