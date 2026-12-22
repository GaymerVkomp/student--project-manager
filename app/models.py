from dataclasses import dataclass
from datetime import date


@dataclass
class User:
    id: int
    username: str
    email: str


@dataclass
class Project:
    id: int
    name: str
    description: str
    owner_id: int


@dataclass
class Task:
    id: int
    title: str
    project_id: int
    assignee_id: int | None = None
    priority: int = 1
    due_date: date | None = None
    status: str = "todo"
