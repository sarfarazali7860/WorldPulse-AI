"""Agent 5: runs the other agents, passes data between them, stores results."""
import logging
from datetime import datetime, timezone

from agents import ranking_agent, research_agent, summarization_agent, verification_agent
from config import FACTCHECK_CACHE_SECONDS, SUMMARY_CACHE_SECONDS, get_setting
from services.news_service import NewsError, fetch_gnews
from utils.helpers import make_id, tokens

log = logging.getLogger("worldpulse.coordinator")


class Coordinator:
    def __init__(self, gemini, database):
        self.gemini = gemini
        self.db = database

    def collect(self, category, country="", query=""):
        """Research agent -> Ranking agent."""
        try:
            data = research_agent.research(category, country, query)
        except Exception as exc:
            log.error("Research agent failed: %s", type(exc).__name__)
            data = {"articles": [], "errors": ["News collection failed. Please refresh."], "notes": []}
        data["articles"] = ranking_agent.rank(data["articles"], query)
        data["fetched_at"] = datetime.now(timezone.utc).isoformat()
        return data

    def _key(self, kind, article):
        return make_id(kind, article["id"], article["title"], article.get("description"),
                       article.get("content"), self.gemini.model)

    def cached(self, kind, article):
        ttl = SUMMARY_CACHE_SECONDS if kind == "summary" else FACTCHECK_CACHE_SECONDS
        try:
            return self.db.get_analysis(self._key(kind, article), ttl)
        except Exception as exc:
            log.error("Cache read failed: %s", type(exc).__name__)
            return None

    def _store(self, kind, article, result):
        if result.get("status") != "ai":
            return  # never cache failures, so the user can retry
        try:
            self.db.save_analysis(self._key(kind, article), article["url"], kind, result)
        except Exception as exc:
            log.error("Cache write failed: %s", type(exc).__name__)

    def briefing(self, article):
        result = self.cached("summary", article)
        if result:
            return result
        try:
            result = summarization_agent.summarize(article, self.gemini)
        except Exception as exc:
            log.error("Summarization agent failed: %s", type(exc).__name__)
            return {"status": "fallback", "error": "The analysis failed unexpectedly. Please try again.",
                    "publisher_description": article.get("description")
                    or "The publisher supplied no description."}
        self._store("summary", article, result)
        return result

    def _extra_evidence(self, article):
        """One targeted GNews search to widen the evidence pool."""
        key = get_setting("GNEWS_API_KEY")
        words = tokens(article["title"])
        terms = [w for w in article["title"].split() if w.strip(".,:;!?'\"()").lower() in words]
        query = " AND ".join(f'"{t.strip(".,:;!?()").replace(chr(34), "")}"' for t in terms[:3])
        if not key or not query:
            return []
        try:
            return fetch_gnews(key, article.get("category", "World"), "", query)
        except NewsError as exc:
            log.warning("Evidence search unavailable: %s", exc)
            return []

    def fact_check(self, article, collected):
        result = self.cached("factcheck", article)
        if result:
            return result
        try:
            candidates = list(collected) + self._extra_evidence(article)
            result = verification_agent.verify(article, candidates, self.gemini)
        except Exception as exc:
            log.error("Verification agent failed: %s", type(exc).__name__)
            return {"status": "unavailable", "claims": [], "related": [],
                    "error": "The fact check failed unexpectedly. Please try again."}
        self._store("factcheck", article, result)
        return result
