from unittest.mock import patch

import pytest
from clickhouse_connect.driver.exceptions import ClickHouseError
from fastapi.testclient import TestClient

EVENT = {"winner_id": "u1", "type": "duel"}
SAVED = dict(EVENT, event_id="e1", timestamp="2026-01-02T10:00:00Z")


def test_lifespan_reuses_and_closes_client(service):
    from src.api.endpoints import create_app

    with patch("src.api.endpoints.ClickhouseClient", return_value=service) as factory:
        with TestClient(create_app()) as client:
            for _ in range(2):
                assert client.get("/api/ready").status_code == 200
            assert service.test_ready.call_count == 2
            factory.assert_called_once()
            service.close.assert_not_called()
        service.close.assert_called_once()


def test_health_without_database(api, service):
    assert api.get("/api/health").json() == {"status": "healthy"}
    service.test_ready.assert_not_called()


@pytest.mark.parametrize(
    "route,method",
    [("ready", "test_ready"), ("stats", "stats"), ("get_users", "get_users")],
)
def test_failure_hides_database_details(api, service, route, method):
    getattr(service, method).side_effect = ClickHouseError("private-test-value")
    response = api.get("/api/" + route)
    assert response.status_code == 503
    assert "private-test-value" not in response.text


def test_create_user(api, service):
    body = {"username": "Mira", "credit": 20}
    service.insert_user.return_value = dict(body, user_id="u1")
    response = api.post("/api/users", json=body)
    assert response.status_code == 201
    assert response.json()["user_id"] == "u1"
    service.insert_user.assert_called_once_with("Mira", 20)


def test_single_event(api, service):
    service.insert_events.return_value = [SAVED], []
    response = api.post("/api/events", json=EVENT)
    assert response.status_code == 201
    assert response.json() == SAVED
    service.insert_events.assert_called_once_with([("u1", "duel")])


@pytest.mark.parametrize("path,body", [("events", EVENT), ("events/batch", [EVENT])])
def test_unknown_winner_is_404(api, service, path, body):
    service.insert_events.return_value = [], ["u1"]
    assert api.post("/api/" + path, json=body).status_code == 404


def test_batch(api, service):
    service.insert_events.return_value = [SAVED, dict(SAVED, event_id="e2")], []
    response = api.post("/api/events/batch", json=[EVENT, EVENT])
    assert response.status_code == 201
    assert response.json()["inserted"] == 2
    service.insert_events.assert_called_once_with([("u1", "duel")] * 2)


@pytest.mark.parametrize(
    "path,body",
    [
        ("users", {"username": "", "credit": 5}),
        ("events", {"winner_id": "u1"}),
        ("events", {"winner_id": "", "type": "duel"}),
        ("events/batch", []),
        ("events/batch", [EVENT] * 1001),
    ],
)
def test_invalid_body(api, service, path, body):
    assert api.post("/api/" + path, json=body).status_code == 422
    service.insert_events.assert_not_called()
    service.insert_user.assert_not_called()


def test_event_filters(api, service):
    service.get_events.return_value = [SAVED]
    response = api.get("/api/events?winner_id=u1&type=duel&limit=2")
    assert response.status_code == 200
    assert response.json() == [SAVED]
    service.get_events.assert_called_once_with(2, "u1", "duel")


@pytest.mark.parametrize(
    "path",
    [
        "events?limit=0",
        "leaderboard?limit=101",
        "daily_activity?days=0",
        "aggregated_activity?days=366",
    ],
)
def test_invalid_range(api, path):
    assert api.get("/api/" + path).status_code == 422


@pytest.mark.parametrize(
    "path,method,args,data",
    [
        ("get_users", "get_users", (), [{"user_id": "u1"}]),
        ("daily_activity?days=3", "daily", (3,), [{"events": 2}]),
        ("aggregated_activity?days=3", "statistics", (3,), [{"events": 2}]),
        ("leaderboard?limit=4", "leaderboard", (4,), [{"wins": 2}]),
        ("stats", "stats", (), {"total_events": 2}),
    ],
)
def test_reads(api, service, path, method, args, data):
    operation = getattr(service, method)
    operation.return_value = data
    response = api.get("/api/" + path)
    assert response.status_code == 200
    assert response.json() == data
    operation.assert_called_once_with(*args)
