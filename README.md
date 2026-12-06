# C1: The AI Claims Expert (Draft Assistant)

**Track:** LLM Apps (Statement C1: The $15-an-hour expert)

## The Problem
In insurance, expertise is a bottleneck. An ordinary office worker receives a messy claim but cannot process it because they lack the specialized knowledge of a Senior Claims Adjuster. The claim waits until an expert is available, causing backlogs.

## The Solution
This is an **LLM-powered Draft Assistant**. It acts as a "first-pass" tool for an ordinary worker. The worker drops the customer's raw text into the app. The LLM analyzes the text, identifies what information is missing, and generates a draft action plan. 

**A qualified human adjuster must always review the AI's draft before acting.**

## What the Demo Shows
1. A raw, unstructured insurance claim (`sample_claim.txt`).
2. `agent.py` sends the text to the Groq (LLM) API.
3. The LLM extracts data and outputs a structured JSON diagnosis.
4. The app prints the missing information and generates a `claim_evaluation.md` draft report.

## Limitations & Human-in-the-Loop
- **Not Authoritative:** The AI does not know specific carrier rules or jurisdiction laws. It provides a *draft* based on general insurance logic. A human must verify the output.
- **Attachments:** This CLI demo only processes text. It does not process image attachments (like the photo mentioned in the sample claim).
- **Privacy:** The app explicitly warns users not to input real PII, as text is sent to a third-party API.

## Setup
```bash
pip install -r requirements.txt
export GROQ_API_KEY="gsk_your_api_key_here"
