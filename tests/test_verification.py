from agents.verification_agent import DISPUTED, INSUFFICIENT, SUPPORTED, UNVERIFIED, find_evidence, verify
from tests.fakes import FakeGemini, article
from utils.retry import AIError

CLAIMS = {"claims": [{"claim": "Example City opened a new river bridge.", "type": "factual"},
                     {"claim": "It may transform trade.", "type": "prediction"}]}
ORIGINAL = article("Example City opens river bridge", "Alpha", "alpha.example.com",
                   "Example City opened a new river bridge on Monday.")
BETA = article("River bridge unveiled in Example City", "Beta", "beta.example.org",
               "Officials confirmed the Example City river bridge is now open to traffic.")
GAMMA = article("Example City bridge ceremony", "Gamma", "gamma.example.net",
                "Drivers crossed the river bridge in Example City after a morning ceremony.")


def finding(source, stance="supports", quote=None):
    return {"claim_index": 0, "evidence_id": source["id"], "stance": stance,
            "quote": quote or source["description"]}


def run(findings, pool=(BETA, GAMMA)):
    gemini = FakeGemini(CLAIMS, {"findings": findings})
    return verify(ORIGINAL, [ORIGINAL, *pool], gemini)


def test_two_independent_publishers_support():
    result = run([finding(BETA), finding(GAMMA)])
    assert result["claims"][0]["status"] == SUPPORTED
    assert result["not_checkable"][0]["type"] == "prediction"
    assert {e["url"] for e in result["claims"][0]["supporting"]} == {BETA["url"], GAMMA["url"]}


def test_one_publisher_is_not_enough():
    assert run([finding(BETA)])["claims"][0]["status"] == INSUFFICIENT


def test_contradiction_is_disputed():
    result = run([finding(BETA), finding(GAMMA, "contradicts")])
    assert result["claims"][0]["status"] == DISPUTED


def test_invented_quotes_and_sources_are_ignored():
    fake_quote = finding(BETA, quote="The bridge cost nine billion dollars")
    fake_source = {"claim_index": 0, "evidence_id": "invented", "stance": "supports",
                   "quote": BETA["description"]}
    result = run([fake_quote, fake_source])
    assert result["claims"][0]["supporting"] == []
    assert result["claims"][0]["status"] == INSUFFICIENT


def test_no_independent_coverage_is_unverified_and_skips_second_call():
    gemini = FakeGemini(CLAIMS)
    result = verify(ORIGINAL, [ORIGINAL], gemini)
    assert result["claims"][0]["status"] == UNVERIFIED and gemini.calls == 1


def test_same_publisher_and_wire_copies_are_not_independent():
    same = article("Example City river bridge update", "Alpha", "alpha.example.com",
                   "More on the Example City river bridge.")
    copy = dict(BETA, id="copy", publisher="Delta", domain="delta.example.com")
    assert find_evidence(ORIGINAL, [same, BETA, copy]) == [BETA]


def test_ai_failure_makes_no_assessment():
    result = verify(ORIGINAL, [BETA], FakeGemini(AIError("unavailable")))
    assert result["status"] == "unavailable" and result["claims"] == []
    assert result["related"][0]["url"] == BETA["url"]
