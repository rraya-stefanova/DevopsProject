"""Opt in with TEST_CLICKHOUSE_DOCKER=1. Uses a new loopback-only container."""

import os
import secrets
import subprocess
import time
from unittest.mock import patch
from uuid import uuid4

import clickhouse_connect
import pytest
from clickhouse_connect.driver.exceptions import ClickHouseError
from fastapi.testclient import TestClient

from src.database.clickhouse_connection import ClickhouseClient
from src.database.queries import ClickhouseQueries


@pytest.mark.skipif(
    os.getenv("TEST_CLICKHOUSE_DOCKER") != "1", reason="Docker test disabled"
)
def test_real_driver_and_api(monkeypatch):
    name = "test_" + uuid4().hex
    password = secrets.token_hex(16)
    monkeypatch.setenv("CLICKHOUSE_PASSWORD", password)
    monkeypatch.setenv("CLICKHOUSE_DATABASE", name)
    container = subprocess.check_output(
        [
            "docker",
            "run",
            "--rm",
            "-d",
            "-p",
            "127.0.0.1::8123",
            "-e",
            "CLICKHOUSE_USER=demo_test",
            "-e",
            "CLICKHOUSE_PASSWORD",
            "clickhouse/clickhouse-server:25.12",
        ],
        text=True,
    ).strip()
    try:
        addr = subprocess.check_output(
            ["docker", "port", container, "8123/tcp"], text=True
        )
        port = int(addr.strip().split(":")[-1])
        for attempt in range(60):
            try:
                raw = clickhouse_connect.get_client(
                    host="127.0.0.1",
                    port=port,
                    username="demo_test",
                    password=password,
                    autogenerate_session_id=False,
                    connect_timeout=2,
                )
                break
            except (ClickHouseError, OSError):
                if attempt == 59:
                    raise
                time.sleep(1)
        db = ClickhouseClient(client=raw, queries=ClickhouseQueries(name))
        try:
            db.setup()
            db.setup()
            from src.api.endpoints import create_app

            with (
                patch("src.api.endpoints.ClickhouseClient", return_value=db),
                TestClient(create_app()) as api,
            ):
                assert api.get("/api/ready").status_code == 200
                users = []
                for username in ["Mira", "Alex"]:
                    r = api.post(
                        "/api/users", json={"username": username, "credit": 20}
                    )
                    assert r.status_code == 201
                    users.append(r.json()["user_id"])
                first = {"winner_id": users[0], "type": "duel"}
                second = {"winner_id": users[1], "type": "final"}
                assert api.post("/api/events", json=first).status_code == 201
                bad = [second, dict(first, winner_id="unknown")]
                assert api.post("/api/events/batch", json=bad).status_code == 404
                assert api.get("/api/stats").json()["total_events"] == 1
                assert (
                    api.post("/api/events/batch", json=[first, second]).status_code
                    == 201
                )
                assert api.get("/api/stats").json() == {
                    "total_users": 2,
                    "total_events": 3,
                    "unique_winners": 2,
                    "event_types": 2,
                }
                assert len(api.get("/api/events?type=duel").json()) == 2
                for _ in range(2):
                    db.aggregate()
                    rows = api.get("/api/aggregated_activity?days=7").json()
                    assert rows == api.get("/api/daily_activity?days=7").json()
                    assert sum(r["events"] for r in rows) == 3
        finally:
            raw.close()
    finally:
        subprocess.run(["docker", "rm", "-f", container], check=True)
