import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture(autouse=True)
def isolated_settings(monkeypatch, tmp_path):
    """Tests never use real keys or the real database."""
    for name in ("GEMINI_API_KEY", "GNEWS_API_KEY", "GEMINI_MODEL"):
        monkeypatch.setenv(name, "")
    monkeypatch.setenv("WORLDPULSE_DB", str(tmp_path / "test.db"))
