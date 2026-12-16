"""Task model: belongs to one project, can have many contributors."""


class Task:
    """A piece of work inside a project.

    assigned_to holds a list of user IDs, which gives a many-to-many link:
    one task can have many users, and one user can be on many tasks.
    """

    STATUSES = ("pending", "complete")

    _next_id = 1
    _all = {}

    def __init__(self, title, project_id, status="pending", assigned_to=None, id=None):
        self.title = title
        self.project_id = project_id
        self.status = status
        self.assigned_to = list(assigned_to or [])
        if id is None:
            id = Task._next_id
        self.id = id
        Task._next_id = max(Task._next_id, id + 1)
        Task._all[self.id] = self

    
    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Task title cannot be empty.")
        self._title = value.strip()

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        if value not in self.STATUSES:
            raise ValueError(f"Status must be one of {self.STATUSES}.")
        self._status = value

    @property
    def is_complete(self):
        return self.status == "complete"


    def mark_complete(self):
        self.status = "complete"

    def assign(self, user):
        """Add a contributor (ignored if already assigned)."""
        if user.id not in self.assigned_to:
            self.assigned_to.append(user.id)

    
    @classmethod
    def create(cls, title, project, contributors=None):
        task = cls(title, project.id)
        for user in contributors or []:
            task.assign(user)
        return task

    @classmethod
    def all(cls):
        return list(cls._all.values())

    @classmethod
    def find_by_id(cls, task_id):
        return cls._all.get(task_id)

    @classmethod
    def clear(cls):
        cls._all = {}
        cls._next_id = 1

    
    def project(self):
        from models.project import Project
        return Project.find_by_id(self.project_id)

    def contributors(self):
        from models.user import User
        return [User.find_by_id(uid) for uid in self.assigned_to if User.find_by_id(uid)]

    
    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "status": self.status,
            "project_id": self.project_id,
            "assigned_to": self.assigned_to,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data["title"],
            data["project_id"],
            data.get("status", "pending"),
            data.get("assigned_to", []),
            id=data["id"],
        )

    def __str__(self):
        mark = "✔" if self.is_complete else "✗"
        return f"[{mark}] {self.title}"

    def __repr__(self):
        return f"Task(id={self.id}, title={self.title!r}, status={self.status!r})"
