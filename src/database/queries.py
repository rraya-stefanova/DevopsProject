class ClickhouseQueries:

    def __init__(self, db_name):
        self.db_name = db_name

    def create_db(self):
        return f"""
            CREATE DATABASE IF NOT EXISTS {self.db_name}
        """

    def create_table_users(self):
        return f"""
            CREATE TABLE IF NOT EXISTS {self.db_name}.users
            (
                user_id String,
                username String,
                timestamp DateTime('UTC')
            )
            ENGINE = MergeTree()
            ORDER BY user_id
        """

    def create_table_events(self):
        return f"""
            CREATE TABLE IF NOT EXISTS {self.db_name}.events
            (
                event_id String,
                timestamp DateTime('UTC'),
                user_id String
            )
            ENGINE = MergeTree()
            ORDER BY (user_id, timestamp, event_id)
        """

    def describe_table(self, table_name):
        return f"DESCRIBE TABLE {self.db_name}.{table_name}"

    def get_users(self):
        return f"""
            SELECT user_id, username, timestamp
            FROM {self.db_name}.users
        """

    def get_daily(self, days):
        return f"""
            SELECT
            toDate(timestamp, 'UTC') AS day,
            count() AS events,
            uniqExact(user_id) AS active_users
            FROM {self.db_name}.events
            WHERE toDate(timestamp, 'UTC') >=
                  toDate(now('UTC')) - {days} - 1)
              AND timestamp <= now('UTC')
            GROUP BY day
            ORDER BY day DESC
        """