"""
Evaluation harness: measures classification accuracy against a held-out
labeled set, and reports retrieval relevance for the RAG step.

Run from the project root: python3 -m eval.run_eval
"""

import json
import time
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

from src.classifier import classify_break
from src.vector_store import retrieve_similar


def run_classification_eval(eval_path="data/eval_labels.csv"):
    eval_df = pd.read_csv(eval_path)
    predictions = []

    print(f"Running classification on {len(eval_df)} held-out examples...")
    for i, row in eval_df.iterrows():
        result = classify_break(row["description"])
        predictions.append(result["category"])
        time.sleep(0.3)  # light rate-limit courtesy

    eval_df["predicted_category"] = predictions
    acc = accuracy_score(eval_df["true_category"], eval_df["predicted_category"])

    print(f"\nClassification accuracy: {acc:.2%}\n")
    print(classification_report(eval_df["true_category"], eval_df["predicted_category"], zero_division=0))

    return eval_df, acc


def run_retrieval_eval(eval_path="data/eval_labels.csv", k=4):
    """
    Simple retrieval relevance check: for each eval query, what fraction
    of the top-k retrieved breaks share the same true category as the query?
    This is a proxy for 'did retrieval pull genuinely relevant precedent'.
    """
    eval_df = pd.read_csv(eval_path)
    relevance_scores = []

    print(f"\nRunning retrieval relevance check (top-{k}) on {len(eval_df)} queries...")
    for i, row in eval_df.iterrows():
        results = retrieve_similar(row["description"], k=k)
        retrieved_categories = [m["break_category"] for m in results["metadatas"][0]]
        relevant = sum(1 for c in retrieved_categories if c == row["true_category"])
        relevance_scores.append(relevant / k)

    avg_relevance = sum(relevance_scores) / len(relevance_scores)
    print(f"Average top-{k} retrieval relevance: {avg_relevance:.2%}")

    return avg_relevance


if __name__ == "__main__":
    eval_df, cls_accuracy = run_classification_eval()
    retrieval_relevance = run_retrieval_eval()

    summary = {
        "classification_accuracy": round(cls_accuracy, 4),
        "retrieval_relevance_at_4": round(retrieval_relevance, 4),
        "eval_set_size": len(eval_df),
    }

    with open("eval/eval_results.json", "w") as f:
        json.dump(summary, f, indent=2)

    print("\nSaved summary to eval/eval_results.json")
    print(json.dumps(summary, indent=2))
