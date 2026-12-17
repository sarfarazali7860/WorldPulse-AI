"""Agent 2: evidence-bound summaries with Gemini, with an honest fallback."""
from utils.retry import AIError
from utils.validators import InvalidAIResponse, validate_summary

_STRINGS = {"type": "array", "items": {"type": "string"}}
SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"}, "main_event": {"type": "string"},
        "takeaways": {**_STRINGS, "minItems": 3, "maxItems": 3},
        "plain_language": {"type": "string"}, "entities": _STRINGS, "limitations": _STRINGS,
    },
    "required": ["summary", "main_event", "takeaways", "plain_language", "entities", "limitations"],
}
INSTRUCTION = (
    "Summarise this news item in 2 to 3 sentences. State the main event, give exactly three key "
    "takeaways, explain it in simple language, list important named entities, and list what "
    "information is missing or incomplete. If the text is very short, keep the takeaways modest "
    "and say so in limitations rather than adding details."
)


def article_text(article):
    """Join description and content without repeating the same opening."""
    description, content = article.get("description", ""), article.get("content", "")
    if content and description and content.startswith(description[:80]):
        return content
    return " ".join(p for p in (description, content) if p)


def limited_text_note(article):
    return (f"Based only on the headline and {len(article_text(article).split())} words of text supplied "
            f"by {article.get('provider') or 'the source'}, not the full article.")


def summarize(article, gemini):
    """Return an AI summary, or a clearly labelled publisher-description fallback."""
    payload = {"headline": article["title"], "publisher": article["publisher"],
               "published": article.get("published") or "unknown", "text": article_text(article)}
    try:
        result = validate_summary(gemini.generate_json(INSTRUCTION, payload, SCHEMA))
    except (AIError, InvalidAIResponse) as exc:
        error = exc if isinstance(exc, AIError) else AIError("invalid_response")
        return {"status": "fallback", "error": error.user_message, "error_kind": error.kind,
                "publisher_description": article.get("description")
                or "The publisher supplied no description."}
    result["limitations"] = [limited_text_note(article)] + result["limitations"]
    return {"status": "ai", "model": gemini.model, **result}
