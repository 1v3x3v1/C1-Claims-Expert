import json
from unittest.mock import MagicMock, patch

import agent


def test_claim_analysis_requires_api_key():
    with patch("agent.client", None):
        result = agent.analyze_claim("My policy is POL-123.")

    assert result["status"] == "Error"
    assert "LLM unavailable" in result["missing_info"]


def test_claim_analysis_accepts_valid_mock_response():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = json.dumps(
        {
            "status": "Incomplete",
            "missing_info": ["Accident date", "Police report"],
            "next_steps": ["Ask for the accident date", "Request the police report"],
        }
    )

    with patch("agent.client") as mock_client:
        mock_client.chat.completions.create.return_value = mock_response
        result = agent.analyze_claim("My policy is POL-123.")

    assert result["status"] == "Incomplete"
    assert "Police report" in result["missing_info"]


def test_empty_claim_is_rejected():
    result = agent.analyze_claim("")

    assert result["status"] == "Error"
    assert result["missing_info"] == "Claim text is empty."


def test_invalid_model_status_is_rejected():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = json.dumps(
        {
            "status": "DefinitelyDone",
            "missing_info": [],
            "next_steps": [],
        }
    )

    with patch("agent.client") as mock_client:
        mock_client.chat.completions.create.return_value = mock_response
        result = agent.analyze_claim("My policy is POL-123.")

    assert result["status"] == "Error"
    assert "Invalid status" in result["missing_info"]


def test_missing_model_fields_are_rejected():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = json.dumps(
        {
            "status": "Incomplete",
        }
    )

    with patch("agent.client") as mock_client:
        mock_client.chat.completions.create.return_value = mock_response
        result = agent.analyze_claim("My policy is POL-123.")

    assert result["status"] == "Error"
    assert "Missing LLM response fields" in result["missing_info"]


def test_missing_claim_file(tmp_path):
    missing_file = tmp_path / "missing.txt"

    try:
        agent.read_claim(missing_file)
    except ValueError as exc:
        assert "not found" in str(exc)
    else:
        raise AssertionError("Missing file should raise ValueError")
