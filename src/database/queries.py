import re


class ClickhouseQueries:

    def __init__(self, db_name):

        if not re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]*", db_name):
            raise ValueError("Invalid database name")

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
                credit Float32,
                last_activity DateTime('UTC')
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
                winner_id String,
                type String
            )
            ENGINE = MergeTree()
            ORDER BY (event_id, timestamp, winner_id, type)
        """

    def create_statistics(self):
        return f"""
            CREATE TABLE IF NOT EXISTS {self.db_name}.daily_statistics
            (
                day Date,
                total_events UInt64,
                unique_winners UInt64,
                updated_at DateTime64(3, 'UTC')
            )
            ENGINE = ReplacingMergeTree(updated_at)
            ORDER BY day
        """

    def drop_table(self, table_name):

        if table_name not in ("users", "events", "daily_statistics"):
            raise ValueError("Invalid table name")

        return f"""
            DROP TABLE IF EXISTS {self.db_name}.{table_name}
        """

    def describe_table(self, table_name):

        if table_name not in ("users", "events", "daily_statistics"):
            raise ValueError("Invalid table name")

        return f"""
            DESCRIBE TABLE {self.db_name}.{table_name}
        """

    def check_users(self):
        return f"""
            SELECT user_id
            FROM {self.db_name}.users
            LIMIT 1
        """

    def check_events(self):
        return f"""
            SELECT event_id
            FROM {self.db_name}.events
            LIMIT 1
        """

    def check_statistics(self):
        return f"""
            SELECT day
            FROM {self.db_name}.daily_statistics
            LIMIT 1
        """

    def get_users(self):
        return f"""
            SELECT
                user_id,
                username,
                credit,
                last_activity
            FROM {self.db_name}.users
        """

    def user_exists(self):
        return f"""
            SELECT 1
            FROM {self.db_name}.users
            WHERE user_id = %(user_id)s
            LIMIT 1
        """

    def existing_users(self):
        return f"""
            SELECT DISTINCT user_id
            FROM {self.db_name}.users
            WHERE user_id IN %(ids)s
        """

    def insert_user(self):
        return {
            "table": f"{self.db_name}.users",

            "column_names": [
                "user_id",
                "username",
                "credit",
                "last_activity"
            ],

            "column_type_names": [
                "String",
                "String",
                "Float32",
                "DateTime('UTC')"
            ]
        }

    def get_events(self):
        return f"""
            SELECT
                event_id,
                timestamp,
                winner_id,
                type
            FROM {self.db_name}.events
            WHERE
                (%(winner)s = '' OR winner_id = %(winner)s)
                AND
                (%(event_type)s = '' OR type = %(event_type)s)
            ORDER BY timestamp DESC, event_id DESC
            LIMIT %(limit)s
        """

    def insert_event(self):
        return {
            "table": f"{self.db_name}.events",

            "column_names": [
                "event_id",
                "timestamp",
                "winner_id",
                "type"
            ],

            "column_type_names": [
                "String",
                "DateTime('UTC')",
                "String",
                "String"
            ]
        }

    def get_daily(self):
        return f"""
            SELECT
                toDate(timestamp, 'UTC') AS day,
                count() AS events,
                uniqExact(winner_id) AS unique_winners

            FROM {self.db_name}.events

            WHERE toDate(timestamp, 'UTC') >=
                  toDate(now('UTC')) - (%(days)s - 1)

              AND timestamp <= now('UTC')

            GROUP BY day
            ORDER BY day DESC
        """

    def get_lead(self):
        return f"""
            SELECT
                u.user_id,
                u.username,
                ifNull(e.total, 0) AS wins

            FROM {self.db_name}.users AS u

            LEFT JOIN
            (
                SELECT
                    winner_id,
                    count() AS total

                FROM {self.db_name}.events

                GROUP BY winner_id
            ) AS e

            ON u.user_id = e.winner_id

            ORDER BY wins DESC, u.user_id ASC

            LIMIT %(count)s
        """

    def stats(self):
        return f"""
            SELECT
                (
                    SELECT uniqExact(user_id)
                    FROM {self.db_name}.users
                ) AS total_users,

                count() AS total_events,

                uniqExact(winner_id) AS unique_winners,

                uniqExact(type) AS event_types

            FROM {self.db_name}.events
        """

    def aggregate(self):
        return f"""
            INSERT INTO {self.db_name}.daily_statistics
            (
                day,
                total_events,
                unique_winners,
                updated_at
            )

            SELECT
                toDate(timestamp, 'UTC') AS day,
                count(),
                uniqExact(winner_id),
                now64(3, 'UTC')

            FROM {self.db_name}.events

            WHERE timestamp <= now('UTC')

            GROUP BY day
        """

    def statistics(self):
        return f"""
            SELECT
                day,
                total_events,
                unique_winners

            FROM {self.db_name}.daily_statistics FINAL

            WHERE day >= toDate(now('UTC')) - (%(days)s - 1)

            ORDER BY day DESC
        """