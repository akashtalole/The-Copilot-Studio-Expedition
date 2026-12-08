import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


@pytest.fixture
def sample():
    def _load(name: str) -> dict:
        return json.loads((ROOT / "samples" / name).read_text())
    return _load


@pytest.fixture(autouse=True)
def _fresh_rate_limiter(monkeypatch):
    import policy
    monkeypatch.setattr(policy, "DEFAULT_LIMITER", policy.ConversationRateLimiter())
