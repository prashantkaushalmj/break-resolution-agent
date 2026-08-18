"""
Classification layer: uses Claude to classify a reconciliation break
description into a root-cause category, with a confidence score.
"""

import json
import os
import anthropic
from dotenv import load_dotenv
load_dotenv()

CATEGORIES = [
    "Timing Difference",
    "Data Entry Error",
    "System Sync Failure",
    "Corporate Action Mismatch",
    "Missing Confirmation",
    "FX Mismatch",
]

MODEL = "claude-sonnet-4-6"

_client = None


def get_client():
    global _client
    if _client is None:
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY not set. Add it to your .env file or export it "
                "in your shell before running."
            )
        _client = anthropic.Anthropic(api_key=api_key)
    return _client


def classify_break(description: str) -> dict:
    """
    Classify a break description into one of the CATEGORIES.
    Returns: {"category": str, "confidence": float}
    """
    client = get_client()
    categories_str = ", ".join(CATEGORIES)

    prompt = f"""You are classifying a financial reconciliation break by root cause.

Valid categories: {categories_str}

Break description: "{description}"

Respond with ONLY a JSON object, no other text, in this exact format:
{{"category": "<one of the valid categories>", "confidence": <float between 0 and 1>}}"""

    message = client.messages.create(
        model=MODEL,
        max_tokens=200,
        messages=[{"role": "user", "content": prompt}],
    )

    raw_text = message.content[0].text.strip()

    # Defensive parsing in case the model wraps JSON in markdown fences
    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`")
        if raw_text.startswith("json"):
            raw_text = raw_text[4:]
        raw_text = raw_text.strip()

    result = json.loads(raw_text)

    if result.get("category") not in CATEGORIES:
        raise ValueError(f"Model returned an invalid category: {result.get('category')}")

    return result


if __name__ == "__main__":
    test_description = (
        "Quantity in System A (1352) does not match System B (717) for the same "
        "trade ID -- likely manual entry error."
    )
    print(classify_break(test_description))
