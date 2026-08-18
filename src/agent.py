"""
Agent wrapper: combines classification + retrieval-grounded recommendation
into a single pipeline. This is the "agent" referenced in the resume bullet.
"""

from src.classifier import classify_break
from src.recommender import recommend_resolution


def resolve_break(description: str, k: int = 4) -> dict:
    """
    Full pipeline: classify the break, retrieve similar past cases,
    and generate a grounded recommendation.
    """
    classification = classify_break(description)
    recommendation = recommend_resolution(description, k=k)

    return {
        "description": description,
        "category": classification["category"],
        "confidence": classification["confidence"],
        "recommendation": recommendation["recommendation"],
        "retrieved_cases": recommendation["retrieved_cases"],
    }


if __name__ == "__main__":
    test_description = (
        "Trade booked in System A on 2026-03-14 but not yet reflected in "
        "System B as of reconciliation run."
    )
    result = resolve_break(test_description)

    print(f"Description: {result['description']}")
    print(f"Predicted category: {result['category']} (confidence: {result['confidence']:.0%})")
    print(f"\nRecommendation:\n{result['recommendation']}")
    print(f"\nGrounded in {len(result['retrieved_cases'])} similar past cases.")
