
from app.models import Task
from app.strategies.task_sorting import TaskSortStrategy


class TaskService:
    def __init__(self):
        self._tasks: list[Task] = []
        self._next_id = 1

    def create_task(
        self,
        title: str,
        project_id: int,
        priority: int = 1,
    ) -> Task:
        if not title.strip():
            raise ValueError("Название задачи не может быть пустым")

        task = Task(
            id=self._next_id,
            title=title,
            project_id=project_id,
            priority=priority,
        )
        self._tasks.append(task)
        self._next_id += 1
        return task

    def get_all(self) -> list[Task]:
        return self._tasks.copy()

    def get_sorted(
        self,
        strategy: TaskSortStrategy,
    ) -> list[Task]:
        return strategy.sort(self.get_all())
