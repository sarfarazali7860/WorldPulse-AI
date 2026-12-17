"""The single retry system of the app (the SDK's own retries are switched off).

Policy: at most 4 attempts, waits of 2s, 4s, 8s (capped at 30s) plus small jitter.
Only temporary failures are retried. Retry-After is respected.
"""
import logging
import random
import re
import time

log = logging.getLogger("worldpulse.retry")

MAX_ATTEMPTS = 4
INITIAL_WAIT = 2.0
MAX_WAIT = 30.0
TOTAL_BUDGET = 90.0  # never keep a user waiting much longer than this
TEMPORARY_CODES = {500, 502, 503, 504}

MESSAGES = {
    "missing_key": "No Gemini API key is configured. Add GEMINI_API_KEY to enable AI features.",
    "invalid_key": "The Gemini API key was rejected. Check that GEMINI_API_KEY is correct and active.",
    "permission": "This API key does not have permission to use the requested Gemini model.",
    "unsupported_model": "The configured Gemini model is not available. Set GEMINI_MODEL to a supported model.",
    "bad_request": "Gemini could not process this request.",
    "rate_limit": "Gemini's rate limit was reached. Please wait a little and try again.",
    "quota": "The daily Gemini quota for this key is used up. Try again after it resets.",
    "unavailable": "Gemini is temporarily busy or unavailable. Please try again in a minute.",
    "timeout": "Gemini took too long to respond. Please try again.",
    "network": "Could not reach Gemini. Check the network connection and try again.",
    "invalid_response": "Gemini returned an incomplete answer. Please try again.",
    "unknown": "The AI request failed unexpectedly. Please try again.",
}


class AIError(Exception):
    """An AI failure with a category and a message that is safe to show users."""

    def __init__(self, kind, retry_after=None):
        self.kind = kind if kind in MESSAGES else "unknown"
        self.retry_after = retry_after
        self.user_message = MESSAGES[self.kind]
        if retry_after:
            self.user_message += f" Suggested wait: {int(retry_after) + 1} seconds."
        super().__init__(self.user_message)


def get_retry_after(exc):
    """Seconds to wait, from the Retry-After header or Google's retryDelay field."""
    headers = getattr(getattr(exc, "response", None), "headers", None)
    value = headers.get("retry-after") if headers else None
    if value is None:
        match = re.search(r"retryDelay['\"]?\s*:\s*['\"](\d+(?:\.\d+)?)s", str(getattr(exc, "details", "")))
        value = match.group(1) if match else None
    try:
        return max(0.0, float(value)) if value is not None else None
    except ValueError:
        return None


def classify(exc):
    """Return (kind, is_retryable)."""
    code = getattr(exc, "code", None)
    name = type(exc).__name__.lower()
    text = f"{getattr(exc, 'status', '')} {getattr(exc, 'message', '')} {getattr(exc, 'details', '')}".lower()
    if isinstance(code, int):
        if code == 429:
            return ("quota", False) if "perday" in text.replace("_", "").replace(" ", "") else ("rate_limit", True)
        if code in TEMPORARY_CODES:
            return "unavailable", True
        if code == 401 or "api_key_invalid" in text or "api key not valid" in text or "api key expired" in text:
            return "invalid_key", False
        if code == 403:
            return "permission", False
        if code == 404:
            return "unsupported_model", False
        if code == 408:
            return "timeout", True
        if 400 <= code < 500:
            return "bad_request", False
        return "unknown", False
    if "timeout" in name or isinstance(exc, TimeoutError):
        return "timeout", True
    if isinstance(exc, ConnectionError) or any(w in name for w in ("connect", "network", "protocol", "proxy", "readerror")):
        return "network", True
    return "unknown", False


def call_with_retry(func, sleep=time.sleep, clock=time.monotonic):
    """Run func(), retrying temporary failures. Raises AIError when it gives up."""
    start = clock()
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            return func()
        except AIError:
            raise
        except Exception as exc:
            kind, retryable = classify(exc)
            retry_after = get_retry_after(exc)
            # Log the category only: exception text can contain request details.
            log.warning("AI call failed (attempt %s/%s): %s, %s, code=%s", attempt, MAX_ATTEMPTS,
                        kind, type(exc).__name__, getattr(exc, "code", None))
            wait = min(MAX_WAIT, INITIAL_WAIT * 2 ** (attempt - 1)) + random.uniform(0, 0.5)
            if retry_after is not None:
                wait = max(wait, retry_after)
            if (not retryable or attempt == MAX_ATTEMPTS or wait > MAX_WAIT + 0.5
                    or clock() - start + wait > TOTAL_BUDGET):
                raise AIError(kind, retry_after) from None
            sleep(wait)
