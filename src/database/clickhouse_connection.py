import os
from datetime import UTC, datetime
from uuid import uuid4

import clickhouse_connect
import dotenv

from src.database.queries import ClickhouseQueries

dotenv.load_dotenv()


class ClickhouseClient:
    def __init__(self, client=None, queries=None):

        self.client = client or clickhouse_connect.get_client(
            host=os.getenv("CLICKHOUSE_HOST"),
            port=int(os.getenv("CLICKHOUSE_PORT", "8123")),
            username=os.getenv("CLICKHOUSE_USER"),
            password=os.getenv("CLICKHOUSE_PASSWORD"),
            autogenerate_session_id=False,
            connect_timeout=3,
            send_receive_timeout=5,
        )

        self.db_name = os.getenv("CLICKHOUSE_DATABASE", "tournament")

        self.queries = queries or ClickhouseQueries(self.db_name)

    def create_db(self):
        query = self.queries.create_db()
        self.client.command(query)

    def create_table_users(self):
        query = self.queries.create_table_users()
        self.client.command(query)

    def create_table_events(self):
        query = self.queries.create_table_events()
        self.client.command(query)

    def create_table_statistics(self):
        query = self.queries.create_statistics()
        self.client.command(query)

    def setup(self):
        self.create_db()
        self.create_table_users()
        self.create_table_events()
        self.create_table_statistics()

    def test_ready(self):
        self.client.query(self.queries.check_users())
        self.client.query(self.queries.check_events())
        self.client.query(self.queries.check_statistics())

    def describe_table(self, table_name):
        query = self.queries.describe_table(table_name)
        result = self.client.query(query)

        return result.result_rows

    def user_exists(self, user_id):
        query = self.queries.user_exists()

        result = self.client.query(query, parameters={"user_id": user_id})

        return bool(result.result_rows)

    def get_users(self):
        query = self.queries.get_users()
        result = self.client.query(query)

        return [
            {"user_id": u, "username": n, "credit": c, "last_activity": t}
            for u, n, c, t in result.result_rows
        ]

    def insert_user(self, username, credit):
        user_id = str(uuid4())
        now = datetime.now(UTC).replace(microsecond=0)

        query = self.queries.insert_user()

        self.client.insert(
            table=query["table"],
            data=[[user_id, username, credit, now]],
            column_names=query["column_names"],
            column_type_names=query["column_type_names"],
        )

        return {
            "user_id": user_id,
            "username": username,
            "credit": credit,
            "last_activity": now,
        }

    def get_events(self, limit, winner_id=None, event_type=None):

        params = {
            "winner": winner_id or "",
            "event_type": event_type or "",
            "limit": limit,
        }

        query = self.queries.get_events()
        result = self.client.query(query, parameters=params)

        return [
            {"event_id": e, "timestamp": t, "winner_id": w, "type": k}
            for e, t, w, k in result.result_rows
        ]

    def insert_events(self, events):
        if not events:
            return [], []
        ids = {winner for winner, event_type in events}

        result = self.client.query(
            self.queries.existing_users(), parameters={"ids": tuple(sorted(ids))}
        )

        existing = {row[0] for row in result.result_rows}

        missing = sorted(ids - existing)

        if missing:
            return [], missing

        now = datetime.now(UTC).replace(microsecond=0)

        rows = [(str(uuid4()), now, winner, kind) for winner, kind in events]

        query = self.queries.insert_event()
        self.client.insert(
            table=query["table"],
            data=rows,
            column_names=query["column_names"],
            column_type_names=query["column_type_names"],
        )

        return [
            {"event_id": e, "timestamp": t, "winner_id": w, "type": k}
            for e, t, w, k in rows
        ], []

    def stats(self):
        query = self.queries.stats()
        result = self.client.query(query)

        users, events, winners, types = result.result_rows[0]

        return {
            "total_users": users,
            "total_events": events,
            "unique_winners": winners,
            "event_types": types,
        }

    def daily(self, days):
        query = self.queries.get_daily()

        result = self.client.query(query, parameters={"days": days})

        return [
            {"day": d, "events": n, "unique_winners": w}
            for d, n, w in result.result_rows
        ]

    def leaderboard(self, limit):
        query = self.queries.get_lead()

        result = self.client.query(query, parameters={"count": limit})

        return [
            {"user_id": u, "username": name, "wins": n}
            for u, name, n in result.result_rows
        ]

    def aggregate(self):
        query = self.queries.aggregate()
        self.client.command(query)

    def statistics(self, days):
        query = self.queries.statistics()

        result = self.client.query(query, parameters={"days": days})

        return [
            {"day": d, "events": n, "unique_winners": w}
            for d, n, w in result.result_rows
        ]

    def drop_table(self, table_name):
        query = self.queries.drop_table(table_name)
        return self.client.command(query)

    def close(self):
        self.client.close()


if __name__ == "__main__":
    client = ClickhouseClient()

    try:
        client.setup()
    finally:
        client.close()
