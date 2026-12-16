"""Base class for anyone stored in the system."""


class Person:
    """A person with a name and an email address.

    User inherits from this class (Person -> User).
    """

    def __init__(self, name, email=""):
        self.name = name    
        self.email = email

    
    @property
    def name(self):
        """The person's name (cannot be empty)."""
        return self._name

    @name.setter
    def name(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Name must be a non-empty string.")
        self._name = value.strip()

    
    @property
    def email(self):
        """The person's email (optional, but must contain '@' if given)."""
        return self._email

    @email.setter
    def email(self, value):
        value = (value or "").strip()
        if value and "@" not in value:
            raise ValueError(f"'{value}' is not a valid email address.")
        self._email = value

    def __str__(self):
        return f"{self.name} <{self.email}>" if self.email else self.name
