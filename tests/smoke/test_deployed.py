"""Read-only checks, explicitly enabled by setting TOURNAMENT_TEST_URL."""

import os

import httpx
import pytest

URL = os.getenv("TOURNAMENT_TEST_URL", "").rstrip("/")
pytestmark = pytest.mark.skipif(
    not URL, reason="Set TOURNAMENT_TEST_URL to enable smoke tests"
)


@pytest.mark.parametrize(
    "path",
    [
        "health",
        "ready",
        "stats",
        "events?limit=2",
        "leaderboard?limit=2",
        "daily_activity?days=7",
        "aggregated_activity?days=7",
    ],
)
def test_deployed(path):
    response = httpx.get(f"{URL}/api/{path}", timeout=10, trust_env=False)
    assert response.status_code == 200, (path, response.status_code)
    data = response.json()
    if path in ("health", "ready"):
        assert data["status"] == {"health": "healthy", "ready": "ready"}[path]
    elif path == "stats":
        for key in ["total_users", "total_events", "unique_winners", "event_types"]:
            assert isinstance(data[key], int) and data[key] >= 0
    else:
        assert isinstance(data, list)
        if "limit=2" in path:
            assert len(data) <= 2
