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
        self.create_table_users()
        self.create_table_events()

    def describe_table(self, table_name):
        self.describe_table(table_name)

    def get_users(self):
        self.get_users()

if __name__ == "__main__":
    client = ClickhouseClient()
    client.create_db()