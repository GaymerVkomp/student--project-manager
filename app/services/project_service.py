from app.models import Project


class ProjectService:
    def __init__(self) -> None:
        self._projects: list[Project] = []
        self._next_id = 1

    def create_project(
        self,
        name: str,
        description: str,
        owner_id: int,
    ) -> Project:
        if not name.strip():
            raise ValueError("Название проекта не может быть пустым")

        if owner_id <= 0:
            raise ValueError("Идентификатор владельца должен быть положительным")

        project = Project(
            id=self._next_id,
            name=name.strip(),
            description=description,
            owner_id=owner_id,
        )
        self._projects.append(project)
        self._next_id += 1
        return project

    def get_all(self) -> list[Project]:
        return self._projects.copy()
