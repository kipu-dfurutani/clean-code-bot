"""User management service demonstrating SOLID-compliant design.

Responsibilities are split across focused classes:

* ``EmailValidator`` – validates email format (Single Responsibility).
* ``UserRepository`` / ``JsonFileUserRepository`` – persistence layer,
  abstracted behind a protocol (Dependency Inversion).
* ``UserService`` – business logic, depends only on the repository
  protocol so storage can be swapped without touching service code
  (Open/Closed, Liskov Substitution).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol


# ── Domain Model ────────────────────────────────────────────────


@dataclass
class User:
    """Represents a registered user."""

    id: int
    name: str
    email: str
    active: bool = True


# ── Validation ──────────────────────────────────────────────────


class ValidationError(Exception):
    """Raised when input data fails validation."""


_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_email(email: str) -> None:
    """Raise ``ValidationError`` if *email* is not a valid address."""
    if not _EMAIL_RE.match(email):
        raise ValidationError(f"Invalid email address: {email!r}")


# ── Repository Protocol & Implementation ────────────────────────


class UserRepository(Protocol):
    """Abstract persistence interface for ``User`` entities."""

    def save(self, user: User) -> None: ...

    def find_by_id(self, user_id: int) -> User | None: ...

    def find_all(self) -> list[User]: ...

    def delete(self, user_id: int) -> bool: ...


class InMemoryUserRepository:
    """Simple in-memory store, useful for tests."""

    def __init__(self) -> None:
        self._store: dict[int, User] = {}

    def save(self, user: User) -> None:
        self._store[user.id] = user

    def find_by_id(self, user_id: int) -> User | None:
        return self._store.get(user_id)

    def find_all(self) -> list[User]:
        return list(self._store.values())

    def delete(self, user_id: int) -> bool:
        return self._store.pop(user_id, None) is not None


class JsonFileUserRepository:
    """Persist users as a JSON file on disk."""

    def __init__(self, path: str | Path = "users.json") -> None:
        self._path = Path(path)
        self._store: dict[int, User] = {}
        self._load()

    def _load(self) -> None:
        if self._path.exists():
            raw = json.loads(self._path.read_text(encoding="utf-8"))
            self._store = {
                int(k): User(**v) for k, v in raw.items()
            }

    def _flush(self) -> None:
        serialisable = {
            str(uid): {
                "id": u.id,
                "name": u.name,
                "email": u.email,
                "active": u.active,
            }
            for uid, u in self._store.items()
        }
        self._path.write_text(
            json.dumps(serialisable, indent=2), encoding="utf-8"
        )

    def save(self, user: User) -> None:
        self._store[user.id] = user
        self._flush()

    def find_by_id(self, user_id: int) -> User | None:
        return self._store.get(user_id)

    def find_all(self) -> list[User]:
        return list(self._store.values())

    def delete(self, user_id: int) -> bool:
        removed = self._store.pop(user_id, None) is not None
        if removed:
            self._flush()
        return removed


# ── Service Layer ───────────────────────────────────────────────


@dataclass
class UserService:
    """Business logic for user management.

    Parameters
    ----------
    repository:
        Any object satisfying the ``UserRepository`` protocol.
    """

    repository: UserRepository
    _next_id: int = field(default=1, init=False)

    def create_user(self, name: str, email: str) -> User:
        """Create and persist a new user.

        Raises
        ------
        ValidationError
            If *name* is empty or *email* is invalid.
        """
        if not name or not name.strip():
            raise ValidationError("Name must not be empty")
        validate_email(email)

        user = User(id=self._next_id, name=name.strip(), email=email.strip())
        self.repository.save(user)
        self._next_id += 1
        return user

    def get_user(self, user_id: int) -> User:
        """Fetch a user by ID.

        Raises
        ------
        KeyError
            If the user does not exist.
        """
        user = self.repository.find_by_id(user_id)
        if user is None:
            raise KeyError(f"User {user_id} not found")
        return user

    def update_user(
        self,
        user_id: int,
        *,
        name: str | None = None,
        email: str | None = None,
    ) -> User:
        """Update fields on an existing user.

        Raises
        ------
        KeyError
            If the user does not exist.
        ValidationError
            If the new *email* is invalid.
        """
        user = self.get_user(user_id)
        if name is not None:
            user.name = name.strip()
        if email is not None:
            validate_email(email)
            user.email = email.strip()
        self.repository.save(user)
        return user

    def deactivate_user(self, user_id: int) -> User:
        """Mark a user as inactive."""
        user = self.get_user(user_id)
        user.active = False
        self.repository.save(user)
        return user

    def delete_user(self, user_id: int) -> None:
        """Remove a user permanently.

        Raises
        ------
        KeyError
            If the user does not exist.
        """
        if not self.repository.delete(user_id):
            raise KeyError(f"User {user_id} not found")

    def list_users(self) -> list[User]:
        """Return all users."""
        return self.repository.find_all()


# ── Demo ────────────────────────────────────────────────────────

if __name__ == "__main__":
    repo = InMemoryUserRepository()
    svc = UserService(repository=repo)

    alice = svc.create_user("Alice", "alice@test.com")
    bob = svc.create_user("Bob", "bob@test.com")
    print("All users:", svc.list_users())

    svc.update_user(alice.id, name="Alice Smith")
    svc.deactivate_user(bob.id)
    print("Alice:", svc.get_user(alice.id))

    svc.delete_user(bob.id)
    print("After delete:", svc.list_users())
