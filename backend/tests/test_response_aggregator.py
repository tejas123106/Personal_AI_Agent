
from backend.services.response_aggregator import (
    aggregate_responses
)


def test_combined_response():

    results = [
        {
            "agent": "gmail",
            "status": "completed",
            "response": "You have 3 unread emails.",
            "sources": []
        },
        {
            "agent": "calendar",
            "status": "completed",
            "response": "You have a meeting at 10 AM.",
            "sources": []
        }
    ]

    output = aggregate_responses(
        "Check emails and meetings",
        results
    )

    assert "Email Summary" in output["response"]

    assert "Calendar and Meetings" in output["response"]

    assert "3 unread emails" in output["response"]

    assert output["successful_tasks"] == 2

    assert output["failed_tasks"] == 0


def test_failed_task():

    results = [
        {
            "agent": "search",
            "status": "failed",
            "response": "Search unavailable.",
            "sources": []
        }
    ]

    output = aggregate_responses(
        "Search latest news",
        results
    )

    assert output["failed_tasks"] == 1

    assert output["successful_tasks"] == 0


def test_empty_results():

    output = aggregate_responses(
        "Test request",
        []
    )

    assert output["successful_tasks"] == 0

    assert output["sources"] == []


def test_source_deduplication():

    source = {
        "title": "Example article",
        "url": "https://example.com"
    }

    results = [
        {
            "agent": "search",
            "status": "completed",
            "response": "Result one",
            "sources": [source]
        },
        {
            "agent": "search",
            "status": "completed",
            "response": "Result two",
            "sources": [source]
        }
    ]

    output = aggregate_responses(
        "Search information",
        results
    )

    assert len(output["sources"]) == 1


def test_empty_agent_response():

    results = [
        {
            "agent": "chat",
            "status": "completed",
            "response": "",
            "sources": []
        }
    ]

    output = aggregate_responses(
        "Test request",
        results
    )

    assert output["failed_tasks"] == 1
