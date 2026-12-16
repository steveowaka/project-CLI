"""Shared test setup: every test gets its own temporary data file."""

import os
import sys

import pytest


sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import User, Project, Task  


@pytest.fixture(autouse=True)
def temp_data_file(tmp_path, monkeypatch):
    path = tmp_path / "test_data.json"
    monkeypatch.setenv("PM_DATA_FILE", str(path))
    User.clear()
    Project.clear()
    Task.clear()
    yield path
