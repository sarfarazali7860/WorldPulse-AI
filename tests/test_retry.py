import pytest

from utils.retry import AIError, call_with_retry


class APIFail(Exception):
    def __init__(self, code, details="", headers=None):
        super().__init__("secret-key-in-message")
        self.code, self.details = code, details
        self.response = type("R", (), {"headers": headers or {}})()


def run(errors):
    """Raise each error in turn, then succeed. Returns (outcome, calls, waits)."""
    calls, waits = [], []

    def func():
        calls.append(1)
        if len(calls) <= len(errors):
            raise errors[len(calls) - 1]
        return "ok"

    try:
        outcome = call_with_retry(func, sleep=waits.append)
    except AIError as exc:
        outcome = exc
    return outcome, len(calls), waits


@pytest.mark.parametrize("code", [500, 502, 503, 504, 429])
def test_temporary_errors_are_retried(code):
    outcome, calls, waits = run([APIFail(code)])
    assert outcome == "ok" and calls == 2 and 2 <= waits[0] <= 2.5


def test_stops_after_four_attempts_with_backoff():
    outcome, calls, waits = run([APIFail(503)] * 10)
    assert outcome.kind == "unavailable" and calls == 4
    assert [int(w) for w in waits] == [2, 4, 8]
    assert "secret" not in outcome.user_message


def test_retry_after_header_and_retry_delay():
    assert run([APIFail(429, headers={"retry-after": "12"})])[2] == [12.0]
    assert run([APIFail(429, details={"retryDelay": "17s"})])[2] == [17.0]


def test_long_retry_after_and_daily_quota_fail_fast():
    outcome, calls, _ = run([APIFail(429, headers={"retry-after": "3600"})])
    assert outcome.kind == "rate_limit" and calls == 1
    outcome, calls, _ = run([APIFail(429, details="GenerateRequestsPerDayPerProject")])
    assert outcome.kind == "quota" and calls == 1


@pytest.mark.parametrize("error,kind", [
    (APIFail(400, "API_KEY_INVALID"), "invalid_key"), (APIFail(401), "invalid_key"),
    (APIFail(403), "permission"), (APIFail(404), "unsupported_model"), (APIFail(400), "bad_request")])
def test_permanent_errors_are_not_retried(error, kind):
    outcome, calls, _ = run([error])
    assert outcome.kind == kind and calls == 1


def test_timeout_is_retried():
    assert run([TimeoutError()])[0] == "ok"
