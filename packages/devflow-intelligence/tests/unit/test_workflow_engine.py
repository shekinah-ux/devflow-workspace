"""
Unit tests for Workflow Engine
"""

import pytest

from src.automation.workflow_engine import (
    TaskStatus,
    WorkflowEngine,
    WorkflowStatus,
)


@pytest.fixture
def engine():
    """Create workflow engine."""
    return WorkflowEngine()


@pytest.fixture
def sample_workflow(engine):
    """Create sample workflow."""
    return engine.create_workflow("test_wf", "Test Workflow")


class TestWorkflowCreation:
    """Test workflow creation."""

    def test_create_workflow(self, engine):
        """Test creating a workflow."""
        wf = engine.create_workflow("wf1", "Workflow 1")
        assert wf.id == "wf1"
        assert wf.name == "Workflow 1"
        assert wf.status == WorkflowStatus.CREATED

    def test_workflow_in_registry(self, engine):
        """Test workflow is registered."""
        engine.create_workflow("wf2", "Workflow 2")  # Removed assignment to unused variable
        assert "wf2" in engine.workflows


class TestTaskManagement:
    """Test task management."""

    def test_add_task(self, engine, sample_workflow):
        """Test adding a task."""
        task = engine.add_task(sample_workflow.id, "task1", "Task 1", lambda: "result")
        assert task.id == "task1"
        assert task.status == TaskStatus.PENDING

    def test_add_task_with_dependencies(self, engine, sample_workflow):
        """Test adding task with dependencies."""
        engine.add_task(sample_workflow.id, "t1", "Task 1", lambda: "r1")
        task = engine.add_task(
            sample_workflow.id, "t2", "Task 2", lambda: "r2", dependencies=["t1"]
        )
        assert "t1" in task.dependencies


class TestDependencyResolution:
    """Test dependency resolution."""

    def test_simple_dependency(self, engine, sample_workflow):
        """Test simple dependency resolution."""
        engine.add_task(sample_workflow.id, "t1", "T1", lambda: 1)
        engine.add_task(sample_workflow.id, "t2", "T2", lambda: 2, ["t1"])

        order = engine._resolve_dependencies(sample_workflow)
        assert len(order) == 2
        assert "t1" in order[0]
        assert "t2" in order[1]

    def test_parallel_tasks(self, engine, sample_workflow):
        """Test parallel task resolution."""
        engine.add_task(sample_workflow.id, "t1", "T1", lambda: 1)
        engine.add_task(sample_workflow.id, "t2", "T2", lambda: 2)

        order = engine._resolve_dependencies(sample_workflow)
        assert len(order) == 1
        assert set(order[0]) == {"t1", "t2"}

    def test_circular_dependency(self, engine, sample_workflow):
        """Test circular dependency detection."""
        engine.add_task(sample_workflow.id, "t1", "T1", lambda: 1, ["t2"])
        engine.add_task(sample_workflow.id, "t2", "T2", lambda: 2, ["t1"])

        with pytest.raises(ValueError, match="Circular"):
            engine._resolve_dependencies(sample_workflow)


class TestWorkflowExecution:
    """Test workflow execution."""

    def test_execute_simple_workflow(self, engine, sample_workflow):
        """Test executing simple workflow."""
        engine.add_task(sample_workflow.id, "t1", "T1", lambda: "result1")

        result = engine.execute_workflow(sample_workflow.id)
        assert result["status"] == "completed"
        assert "t1" in result["results"]

    def test_execute_with_dependencies(self, engine, sample_workflow):
        """Test execution with dependencies."""
        engine.add_task(sample_workflow.id, "t1", "T1", lambda: 1)
        engine.add_task(sample_workflow.id, "t2", "T2", lambda: 2, ["t1"])

        result = engine.execute_workflow(sample_workflow.id)
        assert result["status"] == "completed"

    def test_failed_task(self, engine, sample_workflow):
        """Test handling failed task."""

        def failing_task():
            raise Exception("Task failed")

        engine.add_task(sample_workflow.id, "t1", "T1", failing_task)

        result = engine.execute_workflow(sample_workflow.id)
        assert result["status"] == "failed"

    def test_skipped_task(self, engine, sample_workflow):
        """Test task skipping on dependency failure."""

        def failing():
            raise Exception("Fail")

        engine.add_task(sample_workflow.id, "t1", "T1", failing)
        engine.add_task(sample_workflow.id, "t2", "T2", lambda: 2, ["t1"])

        engine.execute_workflow(sample_workflow.id)  # Removed assignment to unused variable

        t2 = next(t for t in sample_workflow.tasks if t.id == "t2")
        assert t2.status == TaskStatus.SKIPPED


class TestStatistics:
    """Test statistics tracking."""

    def test_statistics_update(self, engine, sample_workflow):
        """Test that statistics update."""
        initial = engine.stats["executed"]

        engine.add_task(sample_workflow.id, "t1", "T1", lambda: 1)
        engine.execute_workflow(sample_workflow.id)

        assert engine.stats["executed"] > initial

    def test_success_tracking(self, engine, sample_workflow):
        """Test success tracking."""
        engine.add_task(sample_workflow.id, "t1", "T1", lambda: 1)
        engine.execute_workflow(sample_workflow.id)

        assert engine.stats["succeeded"] > 0

    def test_failure_tracking(self, engine, sample_workflow):
        """Test failure tracking."""
        engine.add_task(sample_workflow.id, "t1", "T1", lambda: 1 / 0)
        engine.execute_workflow(sample_workflow.id)

        assert engine.stats["failed"] > 0


class TestParallelWorkflowExecution:
    """Test parallel workflow execution."""

    def test_max_workers_configuration(self):
        """Test that max_workers can be configured."""
        engine = WorkflowEngine(max_workers=5)
        assert engine.max_workers == 5

        engine_default = WorkflowEngine()
        assert engine_default.max_workers > 0

    def test_parallel_execution_of_independent_tasks(self, engine, sample_workflow):
        """Test that independent tasks at the same level execute in parallel."""
        import time
        from unittest.mock import Mock

        # Mocks to simulate tasks and track their execution
        mock_task1 = Mock(return_value="result1")
        mock_task2 = Mock(return_value="result2")

        # Simulate a task that takes some time
        def slow_task(mock_obj):
            mock_obj()
            time.sleep(0.1)  # Simulate work
            return "slow_result"

        engine.add_task(sample_workflow.id, "t1", "Task 1", lambda: slow_task(mock_task1))
        engine.add_task(sample_workflow.id, "t2", "Task 2", lambda: slow_task(mock_task2))

        start_time = time.time()
        result = engine.execute_workflow(sample_workflow.id)
        end_time = time.time()

        # Assert that both tasks were called
        mock_task1.assert_called_once()
        mock_task2.assert_called_once()

        # Assert that the workflow completed successfully
        assert result["status"] == "completed"

        # Assert that the total execution time is less than the sum of individual task times,
        # indicating parallel execution.
        # (Each task takes 0.1s, so 2 tasks should take ~0.1s in parallel)
        assert (end_time - start_time) < 0.15  # Allowing a small margin

    def test_skipped_task_in_parallel_execution(self, engine, sample_workflow):
        """Test that a task is skipped if its dependency fails in parallel execution."""

        def failing_task():
            raise Exception("Dependency failed")

        def dependent_task():
            return "Should not run"

        engine.add_task(sample_workflow.id, "t1", "Failing Task", failing_task)
        engine.add_task(
            sample_workflow.id,
            "t2",
            "Dependent Task",
            dependent_task,
            dependencies=["t1"],
        )

        result = engine.execute_workflow(sample_workflow.id)

        assert result["status"] == "failed"
        t1 = next(t for t in sample_workflow.tasks if t.id == "t1")
        t2 = next(t for t in sample_workflow.tasks if t.id == "t2")

        assert t1.status == TaskStatus.FAILED
        assert t2.status == TaskStatus.SKIPPED
        assert "Dependency failed" in t1.error

    def test_error_handling_in_parallel_execution(self, engine, sample_workflow):
        """Test that errors in parallel tasks are caught and workflow status is FAILED."""

        def error_task():
            raise ValueError("Parallel task error")

        engine.add_task(sample_workflow.id, "t1", "Good Task", lambda: "ok")
        engine.add_task(sample_workflow.id, "t2", "Error Task", error_task)

        result = engine.execute_workflow(sample_workflow.id)

        assert result["status"] == "failed"
        t2 = next(t for t in sample_workflow.tasks if t.id == "t2")
        assert t2.status == TaskStatus.FAILED
        assert "Parallel task error" in t2.error
