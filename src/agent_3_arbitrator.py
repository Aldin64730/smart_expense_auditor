import os
import json
import google.generativeai as genai
from dotenv import load_dotenv
from typing import Dict, Any

# Load environment variables from the .env file
load_dotenv()

# Configure the Gemini client using the environment variable
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY is missing! Check your .env file.")

genai.configure(api_key=api_key)

def arbitrate_transaction(flagged_tx: Dict[str, Any]) -> Dict[str, Any]:
    """
    Agent 3: The Arbitrator (LLM Agent)
    Reviews a transaction flagged by Agent 2, evaluates the context, 
    and returns a definitive approval or rejection decision as JSON.
    """

    system_instruction = (
        "You are an expert corporate expense auditor with deep common sense.\n"
        "You are reviewing transactions flagged by a mechanical rules engine.\n"
        "Evaluate the 'vendor' and 'description' to see if it makes business sense.\n"
        "Guidelines:\n"
        "- Standard software, technical training, workspace tools, or client hotel/travel are ACCEPTABLE EXCEPTIONS (Status: APPROVED_WITH_EXCEPTION).\n"
        "- Gaming, personal items, generic retail with vague descriptions, or clear entertainment are VIOLATIONS (Status: REJECTED).\n\n"
        "CRITICAL: You must respond ONLY with a raw JSON object matching this schema. Do not include markdown code blocks.\n"
        "Schema:\n"
        "{\n"
        "  \"status\": \"APPROVED_WITH_EXCEPTION\" or \"REJECTED\",\n"
        "  \"reasoning\": \"A concise, one-sentence explanation justifying your decision based on the corporate guidelines.\"\n"
        "}"
    )

    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        system_instruction=system_instruction
    )

    user_prompt = f"Please review the following flagged transaction:\n{json.dumps(flagged_tx, indent=2)}"

    try:
        response = model.generate_content(
            user_prompt,
            generation_config={
                "response_mime_type": "application/json",
                "temperature": 0.1
            }
        )

        result = json.loads(response.text)
        return result

    except json.JSONDecodeError:
        return {
            "status": "REJECTED",
            "reasoning": "Error: Failed to parse a valid JSON response from the arbitrator agent."
        }
    except Exception as e:
        return {
            "status": "REJECTED",
            "reasoning": f"Error during arbitration processing: {str(e)}"
        }
# --- Example Usage Verification ---
if __name__ == "__main__":
    # Test case 1: An exception that should be approved
    test_tx_1 = {
        "transaction_id": "TX_9901",
        "amount": 1450.00,
        "vendor": "AWS Cloud Services",
        "description": "Exceeded monthly database compute limits due to unexpected data pipeline spike.",
        "flagged_reason": "Amount exceeds maximum mechanical threshold of $1000"
    }

    print("Reviewing Transaction 1...")
    decision_1 = arbitrate_transaction(test_tx_1)
    print(json.dumps(decision_1, indent=2))
    print("-" * 40)

    # Test case 2: A blatant violation
    test_tx_2 = {
        "transaction_id": "TX_9902",
        "amount": 350.00,
        "vendor": "Steam Games",
        "description": "Team building software purchase for morale booster.",
        "flagged_reason": "Blacklisted vendor keyword detected"
    }

    print("Reviewing Transaction 2...")
    decision_2 = arbitrate_transaction(test_tx_2)
    print(json.dumps(decision_2, indent=2))