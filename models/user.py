"""User model: one user has many projects (one-to-many)."""

from models.person import Person


class User(Person):
    """A team member who can own projects and be assigned tasks."""

    
    _next_id = 1     
    _all = {}       

    def __init__(self, name, email="", id=None):
        super().__init__(name, email)
        if id is None:
            id = User._next_id
        self.id = id
        User._next_id = max(User._next_id, id + 1)
        User._all[self.id] = self

    
    @classmethod
    def create(cls, name, email=""):
        """Create a new user, refusing duplicate names."""
        if cls.find_by_name(name):
            raise ValueError(f"A user named '{name}' already exists.")
        return cls(name, email)

    @classmethod
    def all(cls):
        """Return a list of every user."""
        return list(cls._all.values())

    @classmethod
    def find_by_id(cls, user_id):
        return cls._all.get(user_id)

    @classmethod
    def find_by_name(cls, name):
        """Find a user by name (case-insensitive). Returns None if missing."""
        for user in cls._all.values():
            if user.name.lower() == name.strip().lower():
                return user
        return None

    @classmethod
    def clear(cls):
        """Remove every user (used when reloading data and in tests)."""
        cls._all = {}
        cls._next_id = 1

    
    def projects(self):
        """One-to-many: every project owned by this user."""
        from models.project import Project
        return [p for p in Project.all() if p.owner_id == self.id]

    def tasks(self):
        """Many-to-many: every task this user is a contributor on."""
        from models.task import Task
        return [t for t in Task.all() if self.id in t.assigned_to]

    
    def to_dict(self):
        return {"id": self.id, "name": self.name, "email": self.email}

    @classmethod
    def from_dict(cls, data):
        return cls(data["name"], data.get("email", ""), id=data["id"])

    def __repr__(self):
        return f"User(id={self.id}, name={self.name!r}, email={self.email!r})"
