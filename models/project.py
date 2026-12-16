"""Project model: belongs to one user, has many tasks."""

from utils.helpers import parse_date


class Project:
    """A project owned by a single user."""

    _next_id = 1
    _all = {}

    def __init__(self, title, owner_id, description="", due_date=None, id=None):
        self.title = title
        self.owner_id = owner_id
        self.description = description
        self.due_date = due_date   
        if id is None:
            id = Project._next_id
        self.id = id
        Project._next_id = max(Project._next_id, id + 1)
        Project._all[self.id] = self

    
    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Project title cannot be empty.")
        self._title = value.strip()

    @property
    def due_date(self):
        """Due date stored as 'YYYY-MM-DD' text, or None."""
        return self._due_date

    @due_date.setter
    def due_date(self, value):
        self._due_date = parse_date(value) if value else None

    
    @classmethod
    def create(cls, title, owner, description="", due_date=None):
        if cls.find_by_title(title):
            raise ValueError(f"A project titled '{title}' already exists.")
        return cls(title, owner.id, description, due_date)

    @classmethod
    def all(cls):
        return list(cls._all.values())

    @classmethod
    def find_by_id(cls, project_id):
        return cls._all.get(project_id)

    @classmethod
    def find_by_title(cls, title):
        for project in cls._all.values():
            if project.title.lower() == title.strip().lower():
                return project
        return None

    @classmethod
    def search(cls, keyword):
        """Projects whose title or description contains the keyword."""
        keyword = keyword.lower()
        return [
            p for p in cls._all.values()
            if keyword in p.title.lower() or keyword in p.description.lower()
        ]

    @classmethod
    def clear(cls):
        cls._all = {}
        cls._next_id = 1

    
    def owner(self):
        from models.user import User
        return User.find_by_id(self.owner_id)

    def tasks(self):
        """One-to-many: every task in this project."""
        from models.task import Task
        return [t for t in Task.all() if t.project_id == self.id]

    def progress(self):
        """Return how many tasks are complete, e.g. (2, 5)."""
        tasks = self.tasks()
        done = sum(1 for t in tasks if t.is_complete)
        return done, len(tasks)

    
    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "owner_id": self.owner_id,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data["title"],
            data["owner_id"],
            data.get("description", ""),
            data.get("due_date"),
            id=data["id"],
        )

    def __str__(self):
        return f"{self.title} (due {self.due_date or 'no date'})"

    def __repr__(self):
        return f"Project(id={self.id}, title={self.title!r}, owner_id={self.owner_id})"
