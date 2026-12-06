import json
from unittest.mock import MagicMock, patch
import pytest
import agent


def test_missing_api_key():
    with patch("agent.client", None):
        result = agent.analyze_claim("My policy is POL-123.")
    assert result["status"] == "Error"
    assert any("LLM unavailable" in item for item in result["missing_info"])


def test_valid_mock_response():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = json.dumps({
        "status": "Incomplete",
        "missing_info": ["Accident date", "Police report"],
        "next_steps": ["Ask for the accident date", "Request the police report"],
    })
    with patch("agent.client") as mock_client:
        mock_client.chat.completions.create.return_value = mock_response
        result = agent.analyze_claim("My policy is POL-123.")
    assert result["status"] == "Incomplete"
    assert "Police report" in result["missing_info"]


def test_empty_claim():
    result = agent.analyze_claim("")
    assert result["status"] == "Error"
    assert "Claim text is empty." in result["missing_info"]


def test_invalid_status():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = json.dumps({
        "status": "DefinitelyDone",
        "missing_info": [],
        "next_steps": [],
    })
    with patch("agent.client") as mock_client:
        mock_client.chat.completions.create.return_value = mock_response
        result = agent.analyze_claim("My policy is POL-123.")
    assert result["status"] == "Error"
    assert any("Invalid status" in item for item in result["missing_info"])


@pytest.mark.parametrize("response", [
    {"status": "Incomplete"},
    {"status": "Incomplete", "missing_info": "The accident date", "next_steps": []},
    {"status": "Incomplete", "missing_info": [], "next_steps": [], "unexpected": True},
])
def test_invalid_response_shapes(response):
    mock_response = MagicMock()
    mock_response.choices[0].message.content = json.dumps(response)
    with patch("agent.client") as mock_client:
        mock_client.chat.completions.create.return_value = mock_response
        result = agent.analyze_claim("My policy is POL-123.")
    assert result["status"] == "Error"


def test_invalid_json():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = "{not valid JSON"
    with patch("agent.client") as mock_client:
        mock_client.chat.completions.create.return_value = mock_response
        result = agent.analyze_claim("My policy is POL-123.")
    assert result["status"] == "Error"
    assert any("invalid JSON" in item.lower() for item in result["missing_info"])


def test_missing_claim_file(tmp_path):
    with pytest.raises(ValueError, match="not found"):
        agent.read_claim(tmp_path / "missing.txt")


def test_empty_claim_file(tmp_path):
    claim = tmp_path / "claim.txt"
    claim.write_text("", encoding="utf-8")
    with pytest.raises(ValueError, match="empty"):
        agent.read_claim(claim)
