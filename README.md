# C1: The AI Claims Expert

**Track:** LLM Apps (Statement C1: The $15-an-hour expert)

## The Problem
In insurance, billing, and legal paperwork, expertise is the bottleneck. An ordinary office worker receives a messy claim, but they cannot process it because they lack the specialized knowledge of a Senior Claims Adjuster. The claim waits until a credentialed expert is available, causing delays and backlogs.

## The Solution
This is an **LLM-powered Expert Assistant**. It acts as the $15/hr Senior Claims Adjuster. The ordinary worker simply drops the customer's raw email/text into the app. The LLM analyzes the text, identifies exactly what information is missing (e.g., date of accident, police report), and gives the worker a clear, step-by-step action plan. 

The worker doesn't need to know insurance law—the AI guides them.

## What the Demo Shows
1. A raw, unstructured insurance claim (`sample_claim.txt`).
2. `agent.py` sends the text to the Groq (Llama 3.3) LLM.
3. The LLM acts as the expert, outputting a structured JSON diagnosis.
4. The app prints the missing information and the exact next steps for the worker.
5. A formatted `claim_evaluation.md` report is generated.

## Setup
```bash
pip install -r requirements.txt
export GROQ_API_KEY="gsk_your_api_key_here"
