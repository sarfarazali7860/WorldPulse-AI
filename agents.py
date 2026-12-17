from summarizer import summarize_article
from verifier import assess_article
from datetime import datetime, timezone

def rank_article(article):
    # Transparent heuristic: recency signal plus presence of a source and description.
    score = 0
    if article.get("source"): score += 2
    if article.get("description"): score += 1
    published = article.get("published_at", "")
    if published:
        score += 1
    return score

def run_pipeline(article):
    """Coordinator: summarize, assess evidence limits, then return structured output."""
    summary = summarize_article(article)
    verification = assess_article(article)
    return {
        **summary,
        **verification,
        "ranking_score": rank_article(article),
        "analyzed_at": datetime.now(timezone.utc).isoformat(),
    }
