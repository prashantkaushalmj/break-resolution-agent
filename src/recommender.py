"""
Recommendation layer: the RAG step. Retrieves similar historically
resolved breaks from the vector store, then asks Claude to recommend
a resolution grounded in those precedents.
"""

import os
import anthropic
from dotenv import load_dotenv
from src.vector_store import retrieve_similar

load_dotenv()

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


def recommend_resolution(description: str, k: int = 4) -> dict:
    """
    Retrieve k similar historically resolved breaks and ask Claude to
    recommend a resolution grounded in those precedents.

    Returns: {"recommendation": str, "retrieved_cases": list[dict]}
    """
    similar = retrieve_similar(description, k=k)

    docs = similar["documents"][0]
    metas = similar["metadatas"][0]
    distances = similar["distances"][0]

    retrieved_cases = [
        {
            "description": doc,
            "category": meta["break_category"],
            "resolution_taken": meta["resolution_taken"],
            "distance": dist,
        }
        for doc, meta, dist in zip(docs, metas, distances)
    ]

    context_lines = "\n".join(
        f"{i+1}. [{c['category']}] \"{c['description']}\" -> Resolved by: {c['resolution_taken']}"
        for i, c in enumerate(retrieved_cases)
    )

    prompt = f"""A new reconciliation break has been logged:
"{description}"

Here are similar historically resolved breaks, most similar first:
{context_lines}

Based on these precedents, recommend a resolution for the new break.
Briefly explain your reasoning and reference which past case(s) informed it.
Keep the response to 3-4 sentences. Respond in plain prose only -- no
markdown headers, no bullet points, no bold formatting."""

    client = get_client()
    message = client.messages.create(
        model=MODEL,
        max_tokens=300,
        messages=[{"role": "user", "content": prompt}],
    )

    recommendation_text = message.content[0].text.strip()

    # Escape $ signs so Streamlit's markdown renderer doesn't interpret
    # dollar amounts as LaTeX math delimiters (a real bug found during testing).
    recommendation_text = recommendation_text.replace("$", "\\$")

    return {
        "recommendation": recommendation_text,
        "retrieved_cases": retrieved_cases,
    }


if __name__ == "__main__":
    test_description = (
        "Currency conversion discrepancy of $4,200 between systems using "
        "different FX rate sources."
    )
    result = recommend_resolution(test_description)
    print("Recommendation:\n", result["recommendation"])
    print("\nRetrieved cases:")
    for c in result["retrieved_cases"]:
        print(f"  - [{c['category']}] {c['resolution_taken']} (dist={c['distance']:.3f})")