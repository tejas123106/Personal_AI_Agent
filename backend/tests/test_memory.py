
import pytest

from backend.database import long_term_memory as memory


@pytest.fixture(autouse=True)
def setup_test_database(tmp_path, monkeypatch):

    test_db = tmp_path / "test_memory.db"

    monkeypatch.setattr(
        memory,
        "DB_PATH",
        test_db
    )

    memory.initialize_memory_database()


def test_save_memory():

    result = memory.save_memory(
        "user_1",
        "I prefer Python",
        "preference"
    )

    assert result is True


def test_duplicate_memory():

    memory.save_memory(
        "user_1",
        "I prefer Python"
    )

    result = memory.save_memory(
        "user_1",
        "I prefer Python"
    )

    assert result is False


def test_retrieve_memory():

    memory.save_memory(
        "user_1",
        "My project uses LangGraph"
    )

    results = memory.get_memories(
        "user_1"
    )

    assert len(results) == 1

    assert results[0]["content"] == (
        "My project uses LangGraph"
    )


def test_search_memory():

    memory.save_memory(
        "user_1",
        "My backend uses FastAPI"
    )

    results = memory.search_memories(
        "user_1",
        "FastAPI"
    )

    assert len(results) == 1


def test_user_isolation():

    memory.save_memory(
        "user_1",
        "Private information"
    )

    results = memory.get_memories(
        "user_2"
    )

    assert results == []


def test_delete_memory():

    memory.save_memory(
        "user_1",
        "Temporary memory"
    )

    records = memory.get_memories(
        "user_1"
    )

    memory_id = records[0]["id"]

    result = memory.delete_memory(
        "user_1",
        memory_id
    )

    assert result is True

    assert memory.count_memories(
        "user_1"
    ) == 0


def test_unauthorized_deletion():

    memory.save_memory(
        "user_1",
        "Private memory"
    )

    records = memory.get_memories(
        "user_1"
    )

    memory_id = records[0]["id"]

    result = memory.delete_memory(
        "user_2",
        memory_id
    )

    assert result is False

    assert memory.count_memories(
        "user_1"
    ) == 1


def test_clear_memories():

    memory.save_memory(
        "user_1",
        "Memory one"
    )

    memory.save_memory(
        "user_1",
        "Memory two"
    )

    memory.save_memory(
        "user_2",
        "Another user's memory"
    )

    deleted = memory.clear_memories(
        "user_1"
    )

    assert deleted == 2

    assert memory.count_memories(
        "user_1"
    ) == 0

    assert memory.count_memories(
        "user_2"
    ) == 1


def test_empty_memory():

    with pytest.raises(ValueError):

        memory.save_memory(
            "user_1",
            ""
        )


def test_memory_count():

    memory.save_memory(
        "user_1",
        "First memory"
    )

    memory.save_memory(
        "user_1",
        "Second memory"
    )

    assert memory.count_memories(
        "user_1"
    ) == 2


def test_memory_persistence():

    memory.save_memory(
        "user_1",
        "Persistent information"
    )

    memory.initialize_memory_database()

    results = memory.get_memories(
        "user_1"
    )

    assert len(results) == 1

    assert results[0]["content"] == (
        "Persistent information"
    )
