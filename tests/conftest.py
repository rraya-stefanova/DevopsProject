"""No database connection is needed for the unit suite."""

from unittest.mock import Mock, patch

import pytest
from fastapi.testclient import TestClient

from src.database.clickhouse_connection import ClickhouseClient
from src.database.queries import ClickhouseQueries


@pytest.fixture
def driver():
    return Mock(spec_set=["query", "command", "insert", "close"])


@pytest.fixture
def db(driver):
    return ClickhouseClient(client=driver, queries=ClickhouseQueries("test_tournament"))


@pytest.fixture
def service():
    return Mock(spec=ClickhouseClient)


@pytest.fixture
def api(service):
    # Patch before creating the app. Dependency overrides alone do not stop
    # a real connection being opened by the lifespan startup function.
    with patch("src.api.endpoints.ClickhouseClient", return_value=service):
        from src.api.endpoints import create_app

        with TestClient(create_app()) as client:
            yield client
