import json
import os
import sys
import getpass
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# If no key is found in .env, ask the user for it securely
if not GROQ_API_KEY:
    print("⚠️  No API key found in .env file.")
    GROQ_API_KEY = getpass.getpass("Please paste your Groq API Key (input hidden): ").strip()

# Initialize the client
client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None



VALID_STATUSES = {"Complete", "Incomplete", "NeedsReview", "Error"}

REQUIRED_FIELDS = {"status", "missing_info", "next_steps"}



CLAIM_FILE = Path(os.getenv("CLAIM_FILE", "sample_claim.txt"))

REPORT_FILE = Path(os.getenv("REPORT_FILE", "claim_evaluation.md"))





def read_claim(path: Path) -> str:

    try:

        claim = path.read_text(encoding="utf-8").strip()

    except FileNotFoundError:

        raise ValueError(f"Claim file not found: {path}")

    except OSError as exc:

        raise ValueError(f"Unable to read claim file: {exc}") from exc



    if not claim:

        raise ValueError("Claim text is empty")

    return claim





def validate_analysis(value: object) -> dict:

    if not isinstance(value, dict):

        raise ValueError("Response must be a JSON object")



    if set(value) != REQUIRED_FIELDS:

        raise ValueError("Response fields do not match the required schema")



    if value["status"] not in VALID_STATUSES:

        raise ValueError("Invalid status")



    if not isinstance(value["missing_info"], list):

        raise ValueError("missing_info must be a list")



    if not isinstance(value["next_steps"], list):

        raise ValueError("next_steps must be a list")



    for field in ("missing_info", "next_steps"):

        if not all(

            isinstance(item, str) and item.strip()

            for item in value[field]

        ):

            raise ValueError(f"{field} must contain non-empty strings")



    return value





def format_list(value) -> str:

    if isinstance(value, list):

        return "\n".join(f"- {str(item).strip()}" for item in value if str(item).strip())

    return str(value).strip()





def analyze_claim(claim_text: str) -> dict:

    if not isinstance(claim_text, str) or not claim_text.strip():

        return {

            "status": "Error",

            "missing_info": ["Claim text is empty."],

            "next_steps": ["Provide claim text before processing."],

        }



    if client is None:

        return {

            "status": "Error",

            "missing_info": ["LLM unavailable. Please set GROQ_API_KEY."],

            "next_steps": ["Manually review the claim."],

        }



    prompt = f"""

You are assisting a claims worker as a draft-review tool.



Analyze the claim below and return a strict JSON object with exactly these keys:

- "status": one of "Complete", "Incomplete", or "NeedsReview"

- "missing_info": an array of strings (missing items) or an empty array

- "next_steps": an array of strings (actionable worker steps)



Do not determine legal liability or insurance coverage.

Do not invent information.

Do not present draft guidance as verified expert advice.

If the text is unclear or potentially unsafe to act on, use "NeedsReview".



Claim text:

{claim_text}

"""



    try:

        response = client.chat.completions.create(

            messages=[{"role": "user", "content": prompt}],

            model=GROQ_MODEL,

            temperature=0,

            response_format={"type": "json_object"},

        )

        raw = response.choices[0].message.content

        parsed = json.loads(raw)

        return validate_analysis(parsed)

    except json.JSONDecodeError as exc:

        return {

            "status": "Error",

            "missing_info": [f"Invalid JSON: {exc}"],

            "next_steps": ["Manually review the claim."],

        }

    except (AttributeError, IndexError, TypeError, ValueError) as exc:

        return {

            "status": "Error",

            "missing_info": [f"Invalid model response: {exc}"],

            "next_steps": ["Manually review the claim."],

        }

    except Exception as exc:

        return {

            "status": "Error",

            "missing_info": [f"LLM error: {exc}"],

            "next_steps": ["Manually review the claim."],

        }





def write_report(claim_text: str, analysis: dict, path: Path) -> Path:

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")



    report = "# CLAIM PROCESSING REPORT\n\n"

    report += "> **Synthetic demonstration report.** This contains no real claimant or policy information.\n"

    report += "> All model output is draft guidance and requires qualified human review.\n\n"

    report += "**Time:** " + timestamp + "\n\n"

    report += "## 1. Original Claim Text\n\n"

    report += "```text\n" + claim_text + "\n```\n\n"

    report += "## 2. Expert Assessment\n"

    report += "Status: " + str(analysis.get("status", "Unknown")) + "\n\n"

    report += "### Missing Information\n"

    report += format_list(analysis.get("missing_info", [])) + "\n\n"

    report += "### Recommended Next Steps for Worker\n"

    report += format_list(analysis.get("next_steps", [])) + "\n\n"

    report += "## 3. Required Worker Verification\n"

    report += "- [ ] Reviewed the original claim\n"

    report += "- [ ] Checked applicable policy and jurisdiction\n"

    report += "- [ ] Verified missing-information requests\n"

    report += "- [ ] Verified every proposed next step\n"

    report += "- [ ] Recorded follow-up actions\n"



    path.write_text(report, encoding="utf-8")

    return path.resolve()





def main() -> int:

    print("AI Claims Expert started.")

    

    try:

        claim_text = read_claim(CLAIM_FILE)

    except ValueError as exc:

        print(f"Error: {exc}", file=sys.stderr)

        return 1



    print(f"Reading {CLAIM_FILE}...")

    print("Sending claim text to the LLM for draft analysis...\n")



    analysis = analyze_claim(claim_text)

    

    print("AI EXPERT DRAFT")

    print("=" * 60)

    print(f"Status: {analysis['status']}")

    print(f"\nMissing Information:\n{format_list(analysis['missing_info'])}")

    print(f"\nNext Steps:\n{format_list(analysis['next_steps'])}")

    print("=" * 60)



    try:

        report_path = write_report(claim_text, analysis, REPORT_FILE)

    except OSError as exc:

        print(f"Error writing report: {exc}", file=sys.stderr)

        return 1



    print(f"\nDraft report saved to: {report_path}")

    return 0





if __name__ == "__main__":

    raise SystemExit(main())
