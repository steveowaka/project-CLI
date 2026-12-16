"""Save and load all users, projects and tasks to a JSON file."""

import json
import logging
import os

from models import User, Project, Task

logger = logging.getLogger(__name__)


DEFAULT_DATA_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "data.json"
)


def get_data_file():
    return os.environ.get("PM_DATA_FILE", DEFAULT_DATA_FILE)


def load_data(path=None):
    """Read the JSON file and rebuild every object.

    A missing file starts you with empty data.
    A broken (malformed) file prints a warning and also starts empty.
    """
    path = path or get_data_file()
    User.clear()
    Project.clear()
    Task.clear()

    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        logger.info("No data file at %s yet, starting fresh.", path)
        return
    except json.JSONDecodeError as error:
        logger.warning("Data file %s is malformed (%s). Starting fresh.", path, error)
        return

    try:
        for item in data.get("users", []):
            User.from_dict(item)
        for item in data.get("projects", []):
            Project.from_dict(item)
        for item in data.get("tasks", []):
            Task.from_dict(item)
    except (KeyError, TypeError, ValueError) as error:
        logger.warning("Some saved data was invalid and was skipped: %s", error)

    logger.debug("Loaded %d users, %d projects, %d tasks.",
                 len(User.all()), len(Project.all()), len(Task.all()))


def save_data(path=None):
    """Write every object to the JSON file."""
    path = path or get_data_file()
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    data = {
        "users": [u.to_dict() for u in User.all()],
        "projects": [p.to_dict() for p in Project.all()],
        "tasks": [t.to_dict() for t in Task.all()],
    }
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
    except OSError as error:
        logger.error("Could not save data to %s: %s", path, error)
        raise
    logger.debug("Saved data to %s", path)
