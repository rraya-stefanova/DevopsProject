from clickhouse_driver import Client
import dotenv
import os

from database.queries import ClickhouseQueries

dotenv.load_dotenv()

class ClickhouseClient:
    def __init__(self, client = None, queries = None):
        self.client = client or Client(
            host=os.getenv('CLICKHOUSE_HOST'),
            port=9000,
            user=os.getenv('CLICKHOUSE_USER'),
            password=os.getenv('CLICKHOUSE_PASSWORD'),
        )
        print("Client created", self.client)
        self.queries = queries or ClickhouseQueries('tournament')

    def create_db(self):
        query = self.queries.create_db()
        try:
            self.client.execute(query)
        except Exception as e:
            print(e)

    def create_table_users(self):
        query = self.queries.create_table_users()
        self.client.execute(query)

    def create_table_events(self):
        query = self.queries.create_table_events()
        self.client.execute(query)

    def setup(self):
        self.create_db()
        print("Database created")
        self.create_table_users()
        print("Table users created")
        self.create_table_events()
        print("Table events created")

    def test_ready(self):
        self.client.execute("SELECT user_id FROM tournament.users LIMIT 1")
        self.client.execute("SELECT user_id FROM tournament.events LIMIT 1")

    def describe_table(self, table_name):
        self.client.execute(self.queries.describe_table(table_name))

    def get_users(self):
        rows = self.client.execute(self.queries.get_users())
        return [{"user_id": row[0],"username": row[1],"timestamp": row[2]} for row in rows]

if __name__ == "__main__":
    client = ClickhouseClient()
    client.setup()