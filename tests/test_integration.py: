
from app.services.project_service import ProjectService
from app.services.task_service import TaskService
from app.strategies.task_sorting import ByPriorityStrategy


def test_project_and_task_services_work_together():
    project_service = ProjectService()
    task_service = TaskService()

    project = project_service.create_project(
        "Система управления проектами",
        "Учебный проект",
        1,
    )

    task = task_service.create_task(
        "Реализовать авторизацию",
        project.id,
        5,
    )

    assert project.id == task.project_id
    assert task.title == "Реализовать авторизацию"


def test_task_service_uses_sorting_strategy():
    task_service = TaskService()

    task_service.create_task("Обычная задача", 1, 2)
    task_service.create_task("Срочная задача", 1, 5)

    result = task_service.get_sorted(ByPriorityStrategy())

    assert result[0].title == "Срочная задача"
    assert result[1].title == "Обычная задача"
