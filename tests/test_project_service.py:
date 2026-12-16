
import pytest

from app.services.project_service import ProjectService


def test_create_project_with_valid_data():
    service = ProjectService()

    project = service.create_project(
        "Учебный проект",
        "Описание проекта",
        1,
    )

    assert project.id == 1
    assert project.name == "Учебный проект"
    assert project.owner_id == 1


@pytest.mark.parametrize("name", ["", "   "])
def test_create_project_with_empty_name(name):
    service = ProjectService()

    with pytest.raises(ValueError):
        service.create_project(name, "Описание", 1)


def test_create_project_with_invalid_owner_id():
    service = ProjectService()

    with pytest.raises(ValueError):
        service.create_project("Проект", "Описание", 0)


def test_get_all_returns_copy_of_projects():
    service = ProjectService()
    service.create_project("Проект", "Описание", 1)

    projects = service.get_all()
    projects.clear()

    assert len(service.get_all()) == 1
