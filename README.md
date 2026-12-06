# C1: The AI Claims Expert

An LLM-assisted CLI prototype that converts unstructured claim text into draft missing-information checks and next steps for a worker.

## Setup

Set environment variables:

- `GROQ_API_KEY`: Groq API key
- `GROQ_MODEL`: model name
- `CLAIM_FILE`: input text file
- `REPORT_FILE`: generated Markdown report

Example:
```bash
GROQ_API_KEY="your-key" CLAIM_FILE=sample_claim.txt REPORT_FILE=report.md python agent.py
