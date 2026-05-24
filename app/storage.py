from typing import Dict, List, Optional
from app.schemas import Task, TaskStatus

class TaskStorage:
    def __init__(self):
        self._tasks: Dict[int, Task] = {}
        self._next_id: int = 1

    def create(self, task_data: dict, owner_id: int) -> Task:
        task = Task(id=self._next_id, owner_id=owner_id, **task_data)
        self._tasks[self._next_id] = task
        self._next_id += 1
        return task

    def get_by_id(self, task_id: int, owner_id: int) -> Optional[Task]:
        task = self._tasks.get(task_id)
        if task and task.owner_id == owner_id:
            return task
        return None

    def get_by_id_admin(self, task_id: int) -> Optional[Task]:
        return self._tasks.get(task_id)

    def get_all_for_user(self, owner_id: int, status: Optional[TaskStatus] = None,
                        min_priority: Optional[int] = None) -> List[Task]:
        tasks = [t for t in self._tasks.values() if t.owner_id == owner_id]
        if status:
            tasks = [t for t in tasks if t.status == status]
        if min_priority is not None:
            tasks = [t for t in tasks if t.priority >= min_priority]
        return sorted(tasks, key=lambda t: t.id)

    def update_status(self, task_id: int, owner_id: int, new_status: TaskStatus) -> Optional[Task]:
        task = self._tasks.get(task_id)
        if task and task.owner_id == owner_id:
            task.status = new_status
            return task
        return None

    def delete(self, task_id: int, owner_id: int) -> bool:
        task = self._tasks.get(task_id)
        if task and task.owner_id == owner_id:
            del self._tasks[task_id]
            return True
        return False

    def delete_admin(self, task_id: int) -> bool:
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False

    def get_statistics(self) -> dict:
        total = len(self._tasks)
        by_status = {status.value: 0 for status in TaskStatus}
        for task in self._tasks.values():
            by_status[task.status.value] += 1
        return {"total_tasks": total, "by_status": by_status}

    def clear(self):
        """Для тестов: очистка хранилища"""
        self._tasks.clear()
        self._next_id = 1

_storage = TaskStorage()

def get_storage() -> TaskStorage:
    return _storage