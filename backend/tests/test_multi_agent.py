
from backend.services.task_planner import (
    requires_multiple_agents
)

from backend.services.multi_agent_service import (
    execute_agent_task,
    execute_multiple_tasks,
    prepare_task_message,
    AGENT_REGISTRY
)

from backend.agents import supervisor

def test_single_agent_detection():

    tasks = [
        {"agent": "chat", "task": "Explain AI"}
    ]

    assert requires_multiple_agents(tasks) is False

def test_multi_agent_detection():

    tasks = [
        {"agent": "gmail", "task": "Read emails"},
        {"agent": "calendar", "task": "Show meetings"}
    ]

    assert requires_multiple_agents(tasks) is True

def test_unknown_agent():

    result = execute_agent_task(
        "unknown",
        "Test task",
        {"thread_id": "test_user"}
    )

    assert result["status"] == "failed"

def test_agent_execution(monkeypatch):

    def mock_chat(state):

        return {
            "response": "Test response",
            "sources": []
        }

    monkeypatch.setitem(
        AGENT_REGISTRY,
        "chat",
        mock_chat
    )

    result = execute_agent_task(
        "chat",
        "Explain AI",
        {"thread_id": "test_user"}
    )

    assert result["status"] == "completed"

    assert result["response"] == "Test response"

def test_multiple_execution(monkeypatch):

    def mock_agent(state):

        return {
            "response": "Successful response",
            "sources": []
        }

    monkeypatch.setitem(
        AGENT_REGISTRY, "chat", mock_agent
    )

    monkeypatch.setitem(
        AGENT_REGISTRY, "search", mock_agent
    )

    tasks = [
        {"agent": "chat", "task": "Explain AI"},
        {"agent": "search", "task": "Latest AI news"}
    ]

    results = execute_multiple_tasks(
        tasks,
        {"thread_id": "test_user"}
    )

    assert len(results) == 2

    assert all(
        result["status"] == "completed"
        for result in results
    )

def test_calendar_read_only():

    message = prepare_task_message(
        "calendar",
        "Delete tomorrow's meetings"
    )

    assert message == "/calendar tomorrow"

def test_gmail_read_only():

    message = prepare_task_message(
        "gmail",
        "Send an email"
    )

    assert message == "/gmail latest emails"

def test_private_data_restriction(monkeypatch):

    def mock_plan(message):

        return [
            {
                "agent": "gmail",
                "task": "Read private emails"
            },
            {
                "agent": "search",
                "task": "Search the internet"
            }
        ]

    monkeypatch.setattr(
        supervisor,
        "create_task_plan",
        mock_plan
    )

    result = supervisor.plan_multiple_tasks(
        "Read emails and search online"
    )

    assert result == []

def test_allowed_multi_agent_plan(monkeypatch):

    def mock_plan(message):

        return [
            {
                "agent": "gmail",
                "task": "Read unread emails"
            },
            {
                "agent": "calendar",
                "task": "Show tomorrow meetings"
            }
        ]

    monkeypatch.setattr(
        supervisor,
        "create_task_plan",
        mock_plan
    )

    result = supervisor.plan_multiple_tasks(
        "Check emails and meetings"
    )

    assert len(result) == 2

def test_maximum_tasks(monkeypatch):

    def mock_agent(state):

        return {
            "response": "Test response",
            "sources": []
        }

    monkeypatch.setitem(
        AGENT_REGISTRY,
        "chat",
        mock_agent
    )

    tasks = [
        {"agent": "chat", "task": "Test task"}
        for _ in range(5)
    ]

    results = execute_multiple_tasks(
        tasks,
        {"thread_id": "test_user"}
    )

    assert len(results) == 3

def test_agent_failure(monkeypatch):

    def failing_agent(state):

        raise RuntimeError("Test failure")

    monkeypatch.setitem(
        AGENT_REGISTRY,
        "chat",
        failing_agent
    )

    result = execute_agent_task(
        "chat",
        "Test failure",
        {"thread_id": "test_user"}
    )

    assert result["status"] == "failed"