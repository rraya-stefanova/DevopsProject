class ClickhouseQueries:
    def __init__(self, db_name):
        self.db_name = db_name

    @staticmethod
    def create_db():
        return "CREATE DATABASE IF NOT EXISTS tournament"

    @staticmethod
    def create_table_users():
        return ("CREATE TABLE IF NOT EXISTS users "
                "(user_id String, username String, timestamp DateTime)"
                "ENGINE MergeTree;")

    @staticmethod
    def create_table_events():
        return ("CREATE TABLE IF NOT EXISTS events "
                "(event_id String, timestamp DateTime, user_id String)"
                "ENGINE MergeTree;")

    def describe_table(self, table_name):
        return f"DESCRIBE {self.db_name}.{table_name}"

    def get_users(self):
        return f"SELECT * FROM {self.db_name}.users"