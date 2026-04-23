import sys
sys.path.insert(0, "src")

from recall_agent.recall import RecallClient


def test_list_sessions_returns_dict():
    client = RecallClient()
    result = client.list_sessions(limit=3)
    assert isinstance(result, dict)


def test_health_returns_data():
    client = RecallClient()
    result = client.health()
    assert isinstance(result, (dict, list))


def test_schema_check_returns_ok_field():
    client = RecallClient()
    result = client.schema_check()
    assert isinstance(result, dict)
    assert "ok" in result


def test_recall_client_binary_not_found():
    client = RecallClient(binary="nonexistent-binary-xyz")
    result = client._run("--help")
    assert result.ok is False
    assert result.exit_code == 127
    assert "not found" in result.error