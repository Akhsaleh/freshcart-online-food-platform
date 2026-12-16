"""Shared isolated Pytest fixtures for FreshCart MVC application tests."""

from __future__ import annotations

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app import create_app
from app.patterns.singleton import DatabaseManager


@pytest.fixture()
def app(tmp_path):
    DatabaseManager.reset_instance()
    db_file = str(tmp_path / "test_freshcart.db")
    flask_app = create_app(
        {
            "TESTING": True,
            "DATABASE_PATH": db_file,
            "WTF_CSRF_ENABLED": False,
        }
    )
    yield flask_app
    DatabaseManager.reset_instance()


@pytest.fixture()
def client(app):
    return app.test_client()


def login_as(client, email: str, password: str = "Password123!"):
    return client.post(
        "/login",
        data={"identifier": email, "password": password},
        follow_redirects=True,
    )
