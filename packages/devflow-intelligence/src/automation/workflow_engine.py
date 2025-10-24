"""
Workflow Engine - Task Orchestration System

Confidence: 85% (unique feature)
Orchestrates workflows with dependencies, parallel execution, and error recovery.
"""

import concurrent.futures
import os
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any


class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class WorkflowStatus(Enum):
    CREATED = "created"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class Task:
    """A workflow task."""

    id: str
    name: str
    action: Callable
    dependencies: list[str] = field(default_factory=list)
    params: dict[str, Any] = field(default_factory=dict)
    status: TaskStatus = TaskStatus.PENDING
    result: Any = None
    error: str | None = None


@dataclass
class Workflow:
    """A workflow definition."""

    id: str
    name: str
    tasks: list[Task] = field(default_factory=list)
    status: WorkflowStatus = WorkflowStatus.CREATED


class WorkflowEngine:
    """
    Workflow orchestration engine.

    Features: dependency resolution, parallel execution, error handling
    Confidence: 85%
    """

    def __init__(self, state_dir: Path | None = None, max_workers: int | None = None):
        self.state_dir = state_dir or Path("data/workflows")
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.workflows: dict[str, Workflow] = {}
        self.stats = {"executed": 0, "succeeded": 0, "failed": 0}
        self.max_workers = max_workers or min(32, (os.cpu_count() or 1) + 4)

    def create_workflow(self, workflow_id: str, name: str) -> Workflow:
        """Create new workflow."""
        workflow = Workflow(id=workflow_id, name=name)
        self.workflows[workflow_id] = workflow
        return workflow

    def add_task(
        self,
        workflow_id: str,
        task_id: str,
        name: str,
        action: Callable,
        dependencies: list[str] = None,
    ) -> Task:
        """Add task to workflow."""
        workflow = self.workflows[workflow_id]
        task = Task(id=task_id, name=name, action=action, dependencies=dependencies or [])
        workflow.tasks.append(task)
        return task

    def execute_workflow(self, workflow_id: str) -> dict[str, Any]:
        """Execute workflow."""
        workflow = self.workflows[workflow_id]
        workflow.status = WorkflowStatus.RUNNING

        # Resolve dependencies
        order = self._resolve_dependencies(workflow)

        # Execute tasks in parallel using ThreadPoolExecutor
        results: dict[str, Any] = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            for level in order:
                future_to_task = {}
                for task_id in level:
                    task = next(t for t in workflow.tasks if t.id == task_id)
                    # Check dependencies before submitting to executor
                    can_run = True
                    for dep in task.dependencies:
                        if dep not in results or isinstance(results[dep], Exception):
                            task.status = TaskStatus.SKIPPED
                            results[task.id] = None  # Mark as skipped
                            can_run = False
                            break
                    if can_run:
                        future_to_task[executor.submit(self._execute_task, task)] = task

                for future in concurrent.futures.as_completed(future_to_task):
                    task = future_to_task[future]
                    try:
                        results[task.id] = future.result()
                    except Exception as exc:
                        task.status = TaskStatus.FAILED
                        task.error = str(exc)
                        results[task.id] = exc

        # Check status
        failed = sum(1 for t in workflow.tasks if t.status == TaskStatus.FAILED)
        workflow.status = WorkflowStatus.FAILED if failed else WorkflowStatus.COMPLETED

        self.stats["executed"] += 1
        self.stats["succeeded" if failed == 0 else "failed"] += 1

        return {"status": workflow.status.value, "results": results}

    def _resolve_dependencies(self, workflow: Workflow) -> list[list[str]]:
        """Topological sort for dependencies."""
        graph = {t.id: set(t.dependencies) for t in workflow.tasks}
        levels = []
        remaining = set(graph.keys())

        while remaining:
            ready = {
                tid
                for tid in remaining
                if not graph[tid] or all(d not in remaining for d in graph[tid])
            }
            if not ready:
                raise ValueError("Circular dependency")
            levels.append(list(ready))
            remaining -= ready

        return levels

    def _execute_task(self, task: Task) -> Any:
        """Execute single task."""
        task.status = TaskStatus.RUNNING

        # Dependencies are resolved by the workflow engine, so we just execute the task
        try:
            result = task.action(**task.params)
            task.status = TaskStatus.COMPLETED
            task.result = result
            return result
        except Exception as e:
            task.status = TaskStatus.FAILED
            task.error = str(e)
            raise e


if __name__ == "__main__":
    engine = WorkflowEngine()
    wf = engine.create_workflow("test", "Test Workflow")

    engine.add_task(wf.id, "t1", "Task 1", lambda: "Result 1")
    engine.add_task(wf.id, "t2", "Task 2", lambda: "Result 2")
    engine.add_task(wf.id, "t3", "Task 3", lambda: "Result 3", ["t1", "t2"])

    result = engine.execute_workflow(wf.id)
    print(f"Status: {result['status']}")
