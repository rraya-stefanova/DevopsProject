"""Embedded ClickHouse engine. No network, Docker, credentials or existing tables."""

from uuid import uuid4

import pytest
from clickhouse_connect.driver.binding import bind_query

from src.database.queries import ClickhouseQueries


def test_sql_round_trip():
    session = pytest.importorskip("chdb.session")
    engine = session.Session()
    name = "test_" + uuid4().hex
    q = ClickhouseQueries(name)

    def read(sql, **params):
        statement, extra = bind_query(sql, params)
        assert not extra
        return str(engine.query(statement, "TabSeparated")).strip().splitlines()

    try:
        for _ in range(2):
            for sql in [
                q.create_db(),
                q.create_table_users(),
                q.create_table_events(),
                q.create_statistics(),
            ]:
                engine.query(sql)
        assert read(q.stats()) == ["0\t0\t0\t0"]
        engine.query(f"""INSERT INTO {name}.users VALUES
            ('a','Mira',10,now()), ('b','Alex',20,now()), ('c','Dani',30,now())""")
        assert read(q.existing_users(), ids=("a",)) == ["a"]
        engine.query(f"""INSERT INTO {name}.events VALUES
            ('1',now(),'a','duel'), ('2',now(),'a','duel'), ('3',now(),'b','final')""")
        assert read(q.stats()) == ["3\t3\t2\t2"]
        assert read(q.get_lead(), count=3) == ["a\tMira\t2", "b\tAlex\t1", "c\tDani\t0"]
        assert len(read(q.get_events(), winner="a", event_type="duel", limit=10)) == 2
        assert read(q.statistics(), days=7) == []
        for _ in range(2):
            engine.query(q.aggregate())
            assert read(q.statistics(), days=7) == read(q.get_daily(), days=7)
        engine.query(
            f"INSERT INTO {name}.events VALUES ('4',now()-INTERVAL 3 DAY,'a','final')"
        )
        engine.query(q.aggregate())
        assert len(read(q.statistics(), days=1)) == 1
        assert len(read(q.statistics(), days=7)) == 2
        assert read(q.statistics(), days=7) == read(q.get_daily(), days=7)
    finally:
        engine.close()
