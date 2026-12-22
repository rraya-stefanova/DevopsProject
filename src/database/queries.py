class ClickhouseQueries:
    def __init__(self, db_name):
        self.db_name = db_name

    @staticmethod
    def create_db():
        return "CREATE DATABASE IF NOT EXISTS tournament;"


    def create_table_users(self):
        return (f"CREATE TABLE IF NOT EXISTS {self.db_name}.users"
                f"( user_id String,username String,timestamp DateTime('UTC'))"
                f"ENGINE = MergeTree"
                f"ORDER BY user_id;")

    def create_table_events(self):
        return (f"CREATE TABLE IF NOT EXISTS {self.db_name}.events "
                f"(event_id String, timestamp DateTime('UTC'), user_id String)"
                f"ENGINE MergeTree"
                f"ORDER BY (user_id, timestamp, event_id);")

    def describe_table(self, table_name):
        return f"DESCRIBE {self.db_name}.{table_name}"

    def get_users(self):
        return f"SELECT * FROM {self.db_name}.users"