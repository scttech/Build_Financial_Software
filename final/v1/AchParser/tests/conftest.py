"""
Runs the tests against a temporary database, so they never touch the development database.
The container is built from the same SQL scripts as docker/docker-compose.yml.
"""

import os
import time
from pathlib import Path

import pytest
from testcontainers.core.container import DockerContainer

TESTS_DIR = Path(__file__).resolve().parent
SQL_SCRIPTS = TESTS_DIR.parents[1] / "docker" / "db" / "sql_scripts"

database = DockerContainer("postgres:alpine")


def pytest_configure(config):
    database.with_env("POSTGRES_PASSWORD", "postgres")
    database.with_exposed_ports(5432)
    database.with_volume_mapping(str(SQL_SCRIPTS), "/docker-entrypoint-initdb.d", "ro")
    database.start()

    # The server only listens on TCP once the init scripts have finished
    deadline = time.monotonic() + 60
    while database.exec("pg_isready -h 127.0.0.1 -U postgres").exit_code != 0:
        if time.monotonic() > deadline:
            database.stop()
            raise pytest.UsageError("The test database did not start")
        time.sleep(0.5)

    # Must be set before the test modules import the database settings
    os.environ["POSTGRES_HOST"] = database.get_container_host_ip()
    os.environ["POSTGRES_PORT"] = str(database.get_exposed_port(5432))

    # Generated ACH files are written here, and git ignores them
    (TESTS_DIR / "ach_processor" / "output").mkdir(exist_ok=True)


def pytest_unconfigure(config):
    database.stop()


@pytest.fixture(autouse=True)
def empty_tables():
    """Each test starts without any uploaded files or audit records."""
    from final.v1.AchParser.tests.ach_processor.sql_utils import SqlUtils

    SqlUtils.truncate_all()
