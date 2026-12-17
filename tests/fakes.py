"""Test doubles. All names and stories here are fictional."""
from services.news_service import normalize


def article(title, publisher, host, description="", **extra):
    record = normalize(title, f"https://{host}/story/{abs(hash(title + publisher))}", publisher,
                       description, category="World", provider="RSS")
    record.update(extra)
    return record


class FakeGemini:
    model = "test-model"
    available = True

    def __init__(self, *replies):
        self.replies, self.calls = list(replies), 0

    def generate_json(self, instruction, payload, schema):
        self.calls += 1
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


GOOD_SUMMARY = {"summary": "A fictional bridge opened.", "main_event": "Bridge opening",
                "takeaways": ["One", "Two", "Three"], "plain_language": "A new bridge.",
                "entities": ["Example City"], "limitations": []}
