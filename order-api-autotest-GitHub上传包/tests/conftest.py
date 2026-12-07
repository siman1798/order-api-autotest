"""Fixture: every test gets its own fresh SQLite DB and HTTP client."""
import sqlite3
import pytest
from fastapi.testclient import TestClient
from app.main import create_app


@pytest.fixture
def db_path(tmp_path):
    return tmp_path / 'orders.sqlite3'


@pytest.fixture
def api(db_path):
    with TestClient(create_app(db_path)) as client:
        yield client


@pytest.fixture
def order_payload():
    return {'user_id': 42, 'product_id': 1, 'quantity': 1}


@pytest.fixture
def db_rows(db_path):
    """Return rows from the SQLite test DB for white-box data assertions."""
    def query(sql, params=()):
        with sqlite3.connect(db_path) as db:
            return db.execute(sql, params).fetchall()
    return query
