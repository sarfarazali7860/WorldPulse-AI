"""Agent 3: claim extraction and evidence-aware assessment.

The model only extracts claims and says how each piece of evidence relates to them.
The final label is decided by the rules in assess(), not by the model, and a model
stance counts only if it quotes text that really is in that evidence item.
"""
import re

from agents.summarization_agent import article_text, limited_text_note
from utils.helpers import similarity, tokens
from utils.retry import AIError
from utils.validators import InvalidAIResponse, validate_claims

SUPPORTED, DISPUTED = "Supported", "Disputed"
INSUFFICIENT, UNVERIFIED = "Insufficient Evidence", "Unverified"
MAX_EVIDENCE = 8
SYNDICATED = 0.8  # near-identical text is treated as one source (wire copy)
WARNING = ("AI-assisted assessments are not a guarantee of truth. "
           "Consult original sources and primary evidence.")

CLAIM_SCHEMA = {"type": "object", "required": ["claims"], "properties": {"claims": {
    "type": "array", "items": {"type": "object", "required": ["claim", "type"], "properties": {
        "claim": {"type": "string"},
        "type": {"type": "string", "enum": ["factual", "opinion", "prediction"]}}}}}}

STANCE_SCHEMA = {"type": "object", "required": ["findings"], "properties": {"findings": {
    "type": "array", "items": {"type": "object",
                               "required": ["claim_index", "evidence_id", "stance", "quote"],
                               "properties": {
                                   "claim_index": {"type": "integer"}, "evidence_id": {"type": "string"},
                                   "stance": {"type": "string", "enum": ["supports", "contradicts", "unrelated"]},
                                   "quote": {"type": "string"}}}}}}


def evidence_text(article):
    return f"{article['title']}. {article_text(article)}"


def find_evidence(article, candidates, limit=MAX_EVIDENCE):
    """Related reports from other publishers, one per publisher, without syndicated copies."""
    base = tokens(evidence_text(article))
    scored = []
    for other in candidates:
        if (other["id"] == article["id"] or other["domain"] == article["domain"]
                or other["publisher"].lower() == article["publisher"].lower()):
            continue
        shared = base & tokens(evidence_text(other))
        title_shared = tokens(article["title"]) & tokens(other["title"])
        if len(shared) >= 3 and title_shared:
            scored.append((len(shared) + 2 * len(title_shared), other))
    chosen = []
    for _, other in sorted(scored, key=lambda s: -s[0]):
        text = article_text(other) or other["title"]
        duplicate = any(c["domain"] == other["domain"] or c["publisher"] == other["publisher"]
                        or similarity(text, article_text(c) or c["title"]) >= SYNDICATED for c in chosen)
        copy_of_original = similarity(text, article_text(article) or article["title"]) >= SYNDICATED
        if not duplicate and not copy_of_original:
            chosen.append(other)
        if len(chosen) == limit:
            break
    return chosen


def _squash(text):
    return re.sub(r"\W+", " ", text.lower()).strip()


def assess(supporting, contradicting, related_count):
    """Transparent labelling rules. Returns (status, reason)."""
    if contradicting:
        names = ", ".join(e["publisher"] for e in contradicting)
        return DISPUTED, f"Text from {names} appears to contradict this claim."
    if len(supporting) >= 2:
        names = ", ".join(e["publisher"] for e in supporting)
        return SUPPORTED, f"Matching statements were found in {len(supporting)} other publishers: {names}."
    if supporting:
        return INSUFFICIENT, (f"Only one other publisher ({supporting[0]['publisher']}) supports it. "
                              "At least two are required for 'Supported'.")
    if related_count:
        return INSUFFICIENT, "Related coverage was found, but none of the supplied text confirms this claim."
    return UNVERIFIED, "No independent coverage of this claim was found in the available sources."


def _result(claims, evidence, findings, article):
    by_id = {e["id"]: e for e in evidence}
    assessed = []
    for index, claim in enumerate(c for c in claims if c["type"] == "factual"):
        sides = {"supports": {}, "contradicts": {}}
        for f in findings:
            if not isinstance(f, dict) or f.get("claim_index") != index or f.get("stance") not in sides:
                continue
            source = by_id.get(f.get("evidence_id"))  # unknown ids (invented sources) are dropped
            quote = str(f.get("quote") or "")
            if not source or len(_squash(quote)) < 12 or _squash(quote) not in _squash(evidence_text(source)):
                continue
            sides[f["stance"]][source["id"]] = {"publisher": source["publisher"], "title": source["title"],
                                                "url": source["url"], "quote": quote.strip()}
        supporting, contradicting = (list(sides[k].values()) for k in ("supports", "contradicts"))
        status, reason = assess(supporting, contradicting, len(evidence))
        assessed.append({"claim": claim["claim"], "status": status, "reason": reason,
                         "supporting": supporting, "contradicting": contradicting})
    return {
        "status": "ai", "claims": assessed,
        "not_checkable": [c for c in claims if c["type"] != "factual"],
        "related": [{"publisher": e["publisher"], "title": e["title"], "url": e["url"]} for e in evidence],
        "limitations": [limited_text_note(article),
                        "Evidence is limited to headlines and short text from the configured news sources.",
                        "Publishers may rely on the same original source, so agreement is not proof."],
    }


def verify(article, candidates, gemini):
    """Full workflow. On AI failure, returns related links but no assessment."""
    evidence = find_evidence(article, candidates)
    try:
        claims = validate_claims(gemini.generate_json(
            "Extract up to 4 important, checkable factual claims from this news item. Mark opinions "
            "and predictions with their own type. Each claim must be a single self-contained sentence.",
            {"headline": article["title"], "publisher": article["publisher"], "text": article_text(article)},
            CLAIM_SCHEMA))
        factual = [c["claim"] for c in claims if c["type"] == "factual"]
        findings = []
        if factual and evidence:
            data = gemini.generate_json(
                "For each claim, check each evidence item. Report 'supports' or 'contradicts' only when "
                "that item's own text directly addresses the claim, and copy the exact sentence or phrase "
                "from that item into 'quote'. Sharing a topic is 'unrelated'. claim_index starts at 0.",
                {"claims": factual, "evidence": [
                    {"evidence_id": e["id"], "publisher": e["publisher"], "text": evidence_text(e)}
                    for e in evidence]}, STANCE_SCHEMA)
            findings = data.get("findings") if isinstance(data, dict) else None
            if not isinstance(findings, list):
                raise InvalidAIResponse("Findings list is missing.")
    except (AIError, InvalidAIResponse) as exc:
        error = exc if isinstance(exc, AIError) else AIError("invalid_response")
        return {"status": "unavailable", "error": error.user_message, "claims": [],
                "related": [{"publisher": e["publisher"], "title": e["title"], "url": e["url"]}
                            for e in evidence]}
    return _result(claims, evidence, findings, article)
