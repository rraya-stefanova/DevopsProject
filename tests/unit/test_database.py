from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import patch
from uuid import UUID

import pytest

from src.database.clickhouse_connection import ClickhouseClient
from src.database.queries import ClickhouseQueries

NOW = datetime(2026, 1, 2, tzinfo=UTC)


def result(*rows):
    return SimpleNamespace(result_rows=list(rows))


def test_connect(monkeypatch):
    monkeypatch.setenv("CLICKHOUSE_PORT", "8123")
    with patch("clickhouse_connect.get_client") as connect:
        client = ClickhouseClient()
        assert connect.call_args.kwargs["port"] == 8123
        assert connect.call_args.kwargs["autogenerate_session_id"] is False
        client.close()
        connect.return_value.close.assert_called_once()


def test_setup(db, driver):
    db.setup()
    sql = [call.args[0] for call in driver.command.call_args_list]
    assert len(sql) == 4
    for statement, name in zip(
        sql, ["test_tournament", ".users", ".events", ".daily_statistics"]
    ):
        assert "IF NOT EXISTS" in statement.upper()
        assert name in statement


def test_readiness(db, driver):
    db.test_ready()
    assert driver.query.call_count == 3
    driver.command.assert_not_called()


def test_first_user(db, driver):
    user = db.insert_user("Mira", 25.5)
    assert UUID(user["user_id"]).version == 4
    assert user["last_activity"].utcoffset().total_seconds() == 0
    args = driver.insert.call_args.kwargs
    assert args["table"] == "test_tournament.users"
    assert args["column_names"] == ["user_id", "username", "credit", "last_activity"]
    assert args["data"][0] == [user["user_id"], "Mira", 25.5, user["last_activity"]]
    driver.query.assert_not_called()


@pytest.mark.parametrize("found", [True, False])
def test_exists(db, driver, found):
    driver.query.return_value = result((1,)) if found else result()
    assert db.user_exists("u1") is found
    assert driver.query.call_args.kwargs["parameters"] == {"user_id": "u1"}


def test_reads(db, driver):
    driver.query.return_value = result(("u1", "Mira", 25.5, NOW))
    assert db.get_users() == [
        {"user_id": "u1", "username": "Mira", "credit": 25.5, "last_activity": NOW}
    ]
    driver.query.return_value = result(("e1", NOW, "u1", "final"))
    assert db.get_events(2, "u1", "final") == [
        {"event_id": "e1", "timestamp": NOW, "winner_id": "u1", "type": "final"}
    ]
    assert driver.query.call_args.kwargs["parameters"] == {
        "winner": "u1",
        "event_type": "final",
        "limit": 2,
    }


def test_empty_batch(db, driver):
    assert db.insert_events([]) == ([], [])
    driver.query.assert_not_called()
    driver.insert.assert_not_called()


def test_unknown_winner_prevents_all_writes(db, driver):
    driver.query.return_value = result(("u1",))
    assert db.insert_events([("u1", "duel"), ("u2", "final")]) == ([], ["u2"])
    driver.insert.assert_not_called()


def test_batch_uses_one_insert(db, driver):
    driver.query.return_value = result(("u1",), ("u2",))
    events = [("u1", "duel"), ("u2", "final"), ("u1", "duel")]
    created, missing = db.insert_events(events)
    assert missing == []
    assert len({UUID(row["event_id"]) for row in created}) == 3
    driver.query.assert_called_once()
    driver.insert.assert_called_once()
    args = driver.insert.call_args.kwargs
    assert args["table"] == "test_tournament.events"
    assert args["column_names"] == ["event_id", "timestamp", "winner_id", "type"]
    assert [(row[2], row[3]) for row in args["data"]] == events


def test_analytics(db, driver):
    driver.query.return_value = result((3, 5, 2, 1))
    assert db.stats() == {
        "total_users": 3,
        "total_events": 5,
        "unique_winners": 2,
        "event_types": 1,
    }
    driver.query.return_value = result((NOW.date(), 5, 2))
    expected = [{"day": NOW.date(), "events": 5, "unique_winners": 2}]
    assert db.daily(7) == expected
    assert db.statistics(7) == expected
    driver.query.return_value = result(("u1", "Mira", 2))
    assert db.leaderboard(1) == [{"user_id": "u1", "username": "Mira", "wins": 2}]


def test_aggregate(db, driver):
    db.aggregate()
    assert (
        "INSERT INTO test_tournament.daily_statistics"
        in driver.command.call_args.args[0]
    )


def test_table_helpers(db, driver):
    # The driver is a mock. No table is dropped.
    driver.query.return_value = result(("user_id", "String"))
    assert db.describe_table("users") == [("user_id", "String")]
    db.drop_table("events")
    assert (
        "DROP TABLE IF EXISTS test_tournament.events"
        in driver.command.call_args.args[0]
    )


def test_invalid_identifiers(db):
    with pytest.raises(ValueError):
        ClickhouseQueries("invalid name")
    with pytest.raises(ValueError):
        db.describe_table("other")
    with pytest.raises(ValueError):
        db.drop_table("other")
