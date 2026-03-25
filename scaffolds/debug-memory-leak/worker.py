"""Background worker with a memory leak.

The leak: EventDispatcher.on() registers callbacks but they are never
removed when tasks complete. Over many tasks, the listener list grows
unbounded.
"""

import time
from dataclasses import dataclass, field


class EventDispatcher:
    """Simple event system."""

    def __init__(self):
        self._listeners: dict[str, list] = {}

    def on(self, event: str, callback):
        """Register a listener for an event."""
        if event not in self._listeners:
            self._listeners[event] = []
        self._listeners[event].append(callback)

    def off(self, event: str, callback):
        """Remove a listener for an event."""
        if event in self._listeners:
            self._listeners[event] = [cb for cb in self._listeners[event] if cb != callback]

    def emit(self, event: str, data=None):
        """Fire all listeners for an event."""
        for cb in self._listeners.get(event, []):
            cb(data)

    def listener_count(self, event: str = None) -> int:
        """Count registered listeners."""
        if event:
            return len(self._listeners.get(event, []))
        return sum(len(cbs) for cbs in self._listeners.values())


# Global dispatcher
dispatcher = EventDispatcher()


@dataclass
class TaskResult:
    task_id: str
    status: str
    output: str = ""


class TaskWorker:
    """Processes tasks with event-driven lifecycle."""

    def __init__(self, worker_id: str):
        self.worker_id = worker_id
        self.tasks_completed = 0

    def process_task(self, task_id: str, payload: str) -> TaskResult:
        """Process a single task.

        BUG: Registers event listeners for each task but never removes them.
        After processing 1000 tasks, there are 2000 orphaned listeners.
        """
        results = []

        def on_progress(data):
            results.append(f"progress: {data}")

        def on_complete(data):
            results.append(f"complete: {data}")

        # Register listeners for this task
        dispatcher.on(f"task:{task_id}:progress", on_progress)
        dispatcher.on(f"task:{task_id}:complete", on_complete)

        # Simulate work
        dispatcher.emit(f"task:{task_id}:progress", "started")
        output = f"Processed '{payload}' by worker {self.worker_id}"
        dispatcher.emit(f"task:{task_id}:progress", "processing")
        dispatcher.emit(f"task:{task_id}:complete", output)

        self.tasks_completed += 1

        # BUG: listeners for task:{task_id}:progress and task:{task_id}:complete
        # are never removed. They accumulate forever.

        return TaskResult(
            task_id=task_id,
            status="completed",
            output=output,
        )


def run_batch(num_tasks: int = 100) -> dict:
    """Run a batch of tasks and return stats."""
    worker = TaskWorker("worker-1")
    initial_listeners = dispatcher.listener_count()

    for i in range(num_tasks):
        worker.process_task(f"task-{i}", f"payload-{i}")

    final_listeners = dispatcher.listener_count()

    return {
        "tasks_completed": worker.tasks_completed,
        "initial_listeners": initial_listeners,
        "final_listeners": final_listeners,
        "listener_growth": final_listeners - initial_listeners,
        "leak_detected": final_listeners > initial_listeners + 10,
    }
