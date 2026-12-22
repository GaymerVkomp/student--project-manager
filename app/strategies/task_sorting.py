from abc import ABC, abstractmethod

from app.models import Task


class TaskSortStrategy(ABC):
    @abstractmethod
    def sort(self, tasks: list[Task]) -> list[Task]:
        pass


class ByPriorityStrategy(TaskSortStrategy):
    def sort(self, tasks: list[Task]) -> list[Task]:
        return sorted(tasks, key=lambda task: task.priority, reverse=True)


class ByTitleStrategy(TaskSortStrategy):
    def sort(self, tasks: list[Task]) -> list[Task]:
        return sorted(tasks, key=lambda task: task.title.lower())
