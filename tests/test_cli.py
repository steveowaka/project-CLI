"""Tests for the CLI commands and JSON saving/loading (using mock data)."""

import json

from main import main
from models import User, Project, Task
from utils.storage import load_data


def test_full_workflow_is_saved(temp_data_file):
    assert main(["add-user", "--name", "Alex", "--email", "alex@example.com"]) == 0
    assert main(["add-project", "--user", "Alex", "--title", "CLI Tool"]) == 0
    assert main(["add-task", "--project", "CLI Tool", "--title", "Implement add-task",
                 "--assign", "Alex"]) == 0
    assert main(["complete-task", "--id", "1"]) == 0

    saved = json.loads(temp_data_file.read_text())
    assert saved["users"][0]["name"] == "Alex"
    assert saved["projects"][0]["owner_id"] == 1
    assert saved["tasks"][0]["status"] == "complete"
    assert saved["tasks"][0]["assigned_to"] == [1]


def test_data_reloads_from_file(temp_data_file):
    main(["add-user", "--name", "Alex"])
    main(["add-project", "--user", "Alex", "--title", "CLI Tool"])
    load_data()
    assert User.find_by_name("Alex").projects()[0].title == "CLI Tool"


def test_update_project(temp_data_file):
    main(["add-user", "--name", "Alex"])
    main(["add-project", "--user", "Alex", "--title", "CLI Tool"])
    assert main(["update-project", "--project", "1", "--description", "New text",
                 "--due-date", "2026-12-31"]) == 0
    load_data()
    project = Project.find_by_id(1)
    assert project.description == "New text"
    assert project.due_date == "2026-12-31"


def test_unknown_user_gives_error(capsys):
    assert main(["add-project", "--user", "Nobody", "--title", "X"]) == 1
    assert "No user named" in capsys.readouterr().out


def test_unknown_task_gives_error(capsys):
    assert main(["complete-task", "--id", "99"]) == 1
    assert "No task with ID 99" in capsys.readouterr().out


def test_missing_file_starts_empty(temp_data_file):
    load_data()
    assert User.all() == [] and Project.all() == [] and Task.all() == []


def test_malformed_file_starts_empty(temp_data_file):
    temp_data_file.write_text("{ this is not json")
    load_data()
    assert User.all() == []
    assert main(["list-users"]) == 0
