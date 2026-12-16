"""Unit tests for the User, Project and Task classes."""

import pytest

from models import Person, User, Project, Task


def test_user_inherits_from_person():
    user = User.create("Alex", "alex@example.com")
    assert isinstance(user, Person)
    assert str(user) == "Alex <alex@example.com>"


def test_user_ids_count_up():
    first = User.create("Alex")
    second = User.create("Sam")
    assert (first.id, second.id) == (1, 2)


def test_invalid_email_rejected():
    with pytest.raises(ValueError):
        User.create("Alex", "not-an-email")


def test_duplicate_user_rejected():
    User.create("Alex")
    with pytest.raises(ValueError):
        User.create("alex")


def test_user_has_many_projects():
    alex = User.create("Alex")
    Project.create("CLI Tool", alex)
    Project.create("Website", alex)
    assert [p.title for p in alex.projects()] == ["CLI Tool", "Website"]


def test_due_date_is_normalised():
    alex = User.create("Alex")
    project = Project.create("CLI Tool", alex, due_date="31 Dec 2026")
    assert project.due_date == "2026-12-31"


def test_bad_due_date_rejected():
    alex = User.create("Alex")
    with pytest.raises(ValueError):
        Project.create("CLI Tool", alex, due_date="not a date")


def test_project_search():
    alex = User.create("Alex")
    Project.create("CLI Tool", alex, "command line app")
    Project.create("Website", alex, "landing page")
    assert [p.title for p in Project.search("command")] == ["CLI Tool"]


def test_task_many_to_many():
    alex, sam = User.create("Alex"), User.create("Sam")
    project = Project.create("CLI Tool", alex)
    task1 = Task.create("Write tests", project, [alex, sam])
    task2 = Task.create("Write docs", project, [sam])
    assert task1.contributors() == [alex, sam]
    assert sam.tasks() == [task1, task2]


def test_mark_complete_and_progress():
    alex = User.create("Alex")
    project = Project.create("CLI Tool", alex)
    task = Task.create("Write tests", project)
    Task.create("Write docs", project)
    task.mark_complete()
    assert task.is_complete
    assert project.progress() == (1, 2)


def test_invalid_status_rejected():
    alex = User.create("Alex")
    project = Project.create("CLI Tool", alex)
    task = Task.create("Write tests", project)
    with pytest.raises(ValueError):
        task.status = "maybe"
