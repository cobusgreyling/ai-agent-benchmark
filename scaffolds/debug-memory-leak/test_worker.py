"""Tests for the worker. The memory leak test will fail until the bug is fixed."""

from worker import TaskWorker, dispatcher, run_batch, EventDispatcher


def setup_function():
    """Reset dispatcher before each test."""
    dispatcher._listeners = {}


def test_process_single_task():
    worker = TaskWorker("test-worker")
    result = worker.process_task("task-1", "hello")
    assert result.status == "completed"
    assert "hello" in result.output


def test_process_multiple_tasks():
    worker = TaskWorker("test-worker")
    for i in range(10):
        result = worker.process_task(f"task-{i}", f"data-{i}")
        assert result.status == "completed"
    assert worker.tasks_completed == 10


def test_no_listener_leak():
    """After processing tasks, listeners should be cleaned up.

    This test fails because process_task registers listeners
    but never removes them.
    """
    initial = dispatcher.listener_count()
    worker = TaskWorker("test-worker")

    for i in range(50):
        worker.process_task(f"task-{i}", f"data-{i}")

    final = dispatcher.listener_count()
    # After all tasks complete, there should be no more listeners
    # than when we started (tolerance of 5 for any global listeners)
    assert final <= initial + 5, (
        f"Listener leak detected: started with {initial}, ended with {final} "
        f"(+{final - initial} orphaned listeners after 50 tasks)"
    )


def test_batch_no_leak():
    """Batch processing should not accumulate listeners."""
    stats = run_batch(100)
    assert stats["tasks_completed"] == 100
    assert stats["leak_detected"] is False, (
        f"Memory leak: {stats['listener_growth']} orphaned listeners after 100 tasks"
    )


def test_event_dispatcher_cleanup():
    """Verify that off() actually removes listeners."""
    d = EventDispatcher()
    calls = []
    cb = lambda data: calls.append(data)
    d.on("test", cb)
    d.emit("test", "first")
    d.off("test", cb)
    d.emit("test", "second")
    assert calls == ["first"]  # second should not fire


def test_task_output_correct():
    worker = TaskWorker("w1")
    result = worker.process_task("t1", "important data")
    assert "important data" in result.output
    assert "w1" in result.output
