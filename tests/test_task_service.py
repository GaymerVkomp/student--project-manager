
import pytest

from app.services.task_service import TaskService
from app.strategies.task_sorting import (
    ByPriorityStrategy,
    ByTitleStrategy,
)


def test_create_task_with_valid_data():
    service = TaskService()

    task = service.create_task("Создать авторизацию", 1, 3)

    assert task.id == 1
    assert task.title == "Создать авторизацию"
    assert task.project_id == 1
    assert task.priority == 3


@pytest.mark.parametrize("title", ["", "   "])
def test_create_task_with_empty_title(title):
    service = TaskService()

    with pytest.raises(ValueError):
        service.create_task(title, 1)


@pytest.mark.parametrize("priority", [0, 6, -1])
def test_create_task_with_invalid_priority(priority):
    service = TaskService()

    with pytest.raises(ValueError):
        service.create_task("Задача", 1, priority)


@pytest.mark.parametrize("project_id", [0, -1])
def test_create_task_with_invalid_project_id(project_id):
    service = TaskService()

    with pytest.raises(ValueError):
        service.create_task("Задача", project_id)


def test_create_task_uses_default_priority():
    service = TaskService()

    task = service.create_task("Задача", 1)

    assert task.priority == 1


def test_get_all_returns_copy_of_tasks():
    service = TaskService()
    service.create_task("Задача", 1)

    tasks = service.get_all()
    tasks.clear()

    assert len(service.get_all()) == 1


def test_tasks_are_sorted_by_priority():
    service = TaskService()
    service.create_task("Обычная задача", 1, 2)
    service.create_task("Срочная задача", 1, 5)

    result = service.get_sorted(ByPriorityStrategy())

    assert [task.priority for task in result] == [5, 2]


def test_tasks_are_sorted_by_title():
    service = TaskService()
    service.create_task("Чтение", 1)
    service.create_task("Авторизация", 1)

    result = service.get_sorted(ByTitleStrategy())

    assert [task.title for task in result] == [
        "Авторизация",
        "Чтение",
    ]
