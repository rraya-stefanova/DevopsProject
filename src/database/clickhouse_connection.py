from clickhouse_driver import Client
import dotenv
import os

from src.database.queries import ClickhouseQueries

dotenv.load_dotenv()

class ClickhouseClient:
    def __init__(self, client = None, queries = None):
        self.client = client or Client(
            host=os.getenv("CLICKHOUSE_HOST"),
            port=int(os.getenv("CLICKHOUSE_PORT", "9000")),
            user=os.getenv("CLICKHOUSE_USER"),
            password=os.getenv("CLICKHOUSE_PASSWORD"),
            connect_timeout=3,
            send_receive_timeout=5
        )
        self.queries = queries or ClickhouseQueries(os.getenv("CLICKHOUSE_DATABASE", "tournament"))

    def create_db(self):
        query = self.queries.create_db()
        self.client.execute(query)

    def create_table_users(self):
        query = self.queries.create_table_users()
        self.client.execute(query)

    def create_table_events(self):
        query = self.queries.create_table_events()
        self.client.execute(query)

    def setup(self):
        self.create_db()
        self.create_table_users()
        self.create_table_events()

    def test_ready(self):
        self.client.execute("SELECT user_id FROM tournament.users LIMIT 1")
        self.client.execute("SELECT user_id FROM tournament.events LIMIT 1")

    def describe_table(self, table_name):
        self.client.execute(self.queries.describe_table(table_name))

    def get_users(self):
        rows = self.client.execute(self.queries.get_users())
        return [{"user_id": row[0],"username": row[1],"timestamp": row[2]} for row in rows]

    def daily(self, days):
        rows = self.client.execute(self.queries.get_daily(days))
        return [dict(day=d, events=n, active_users=a) for d, n, a in rows]

    def leaderboard(self, limit):
        rows = self.client.execute("""
            SELECT u.user_id, u.username, ifNull(e.total, 0) AS event_count
            FROM (SELECT user_id, argMax(username, timestamp) AS username
                  FROM tournament.users GROUP BY user_id) AS u
            LEFT JOIN (SELECT user_id, count() AS total
                       FROM tournament.events GROUP BY user_id) AS e
            ON u.user_id = e.user_id
            ORDER BY event_count DESC, u.user_id ASC LIMIT %(count)s
        """, {"count": limit})
        return [dict(user_id=u, username=name, event_count=n) for u, name, n in rows]

    def close(self):
        self.client.disconnect()

if __name__ == "__main__":
    client = ClickhouseClient()
    client.setup()