import os
import json
from unittest.mock import patch, MagicMock
import agent

def test_claim_analysis():
    print("Running C1 Claims Expert Test...")
    
    # Mock claim text
    test_claim = "My policy is POL-123. I crashed my car. Fix it."
    
    # Test fallback (No API Key)
    with patch('agent.client', None):
        result = agent.analyze_claim(test_claim)
        assert result["status"] == "Error"
        assert "LLM unavailable" in result["missing_info"]
        print("✅ Fallback logic test passed.")

    # Test LLM Mock (Simulate API Key present)
    mock_response = MagicMock()
    mock_response.choices[0].message.content = json.dumps({
        "status": "Incomplete",
        "missing_info": "Missing date of accident and police report.",
        "next_steps": "Contact customer to ask for accident date."
    })
    
    with patch('agent.client') as mock_client:
        mock_client.chat.completions.create.return_value = mock_response
        result = agent.analyze_claim(test_claim)
        
        assert result["status"] == "Incomplete"
        assert "police report" in result["missing_info"]
        print("✅ LLM analysis test passed.")

    print("All tests passed.")

if __name__ == "__main__":
    test_claim_analysis()
