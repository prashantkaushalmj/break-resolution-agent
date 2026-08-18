# AI Break Resolution Agent

A RAG-powered LLM agent that classifies financial reconciliation breaks by root cause and recommends resolutions by retrieving similar historically resolved breaks — grounding recommendations in precedent rather than a cold model guess.

Built to explore applying retrieval-augmented generation and LLM-based classification to a real operational problem in reconciliation and exception handling.

> **Note on data:** All data in this repository is synthetically generated (via [Faker](https://faker.readthedocs.io/)). No real account, trade, client, or institutional data is used anywhere in this project.

## How it works

```
New break description
        |
        v
 ┌─────────────┐     ┌──────────────────────┐
 │ Classifier  │     │ Vector store (Chroma)│
 │ (Claude)    │     │ historical resolved  │
 │             │     │ breaks, embedded     │
 └──────┬──────┘     └──────────┬───────────┘
        │                       │
   category +              top-k similar
   confidence              past cases
        │                       │
        └───────────┬───────────┘
                     v
          ┌─────────────────────┐
          │  Recommender (RAG)  │
          │  Claude + retrieved │
          │  precedent context  │
          └──────────┬──────────┘
                      v
         Grounded resolution recommendation
```

1. **Classify** — the break description is sent to Claude, which classifies it into one of six root-cause categories with a confidence score.
2. **Retrieve** — the same description is embedded and used to query a ChromaDB vector store of historically resolved breaks, returning the most similar past cases.
3. **Recommend** — Claude is given the new break plus the retrieved precedents and asked to recommend a resolution, explaining which past case(s) informed it.
4. **Evaluate** — a held-out labeled set measures classification accuracy and retrieval relevance.

## Setup

```bash
git clone https://github.com/<your-username>/break-resolution-agent.git
cd break-resolution-agent
pip install -r requirements.txt
cp .env.example .env   # then add your Anthropic API key to .env
```

## Usage

```bash
# 1. Generate the synthetic dataset
python3 data/generate_synthetic_breaks.py

# 2. Index it into the vector store
python3 src/vector_store.py

# 3. Try the agent end-to-end on a single example
python3 src/agent.py

# 4. Run the evaluation suite
python3 -m eval.run_eval

# 5. Launch the interactive UI
streamlit run app/streamlit_app.py
```

## Evaluation results

_Populated after running `eval/run_eval.py` — see `eval/eval_results.json`._

| Metric | Score |
|---|---|
| Classification accuracy | TBD |
| Retrieval relevance (top-4) | TBD |
| Eval set size | 40 |

## Project structure

```
break-resolution-agent/
├── data/                          # Synthetic dataset + eval labels
│   ├── generate_synthetic_breaks.py
│   ├── breaks_dataset.csv
│   └── eval_labels.csv
├── src/
│   ├── vector_store.py            # ChromaDB indexing + retrieval
│   ├── classifier.py              # LLM classification
│   ├── recommender.py             # RAG-grounded recommendation
│   └── agent.py                   # Combined pipeline
├── eval/
│   └── run_eval.py                # Accuracy + retrieval relevance
├── app/
│   └── streamlit_app.py           # Interactive UI
├── requirements.txt
└── .env.example
```

## Tech stack

Python, Anthropic Claude API, ChromaDB (vector store), pandas, Faker (synthetic data), scikit-learn (evaluation), Streamlit (UI).

## What I'd improve with more time

- Swap the default local embedding model for a dedicated embeddings API for better semantic quality at scale
- Add active-learning style feedback so analyst corrections improve future retrieval
- Batch/async classification for higher-throughput evaluation runs
- Human-in-the-loop review step before any auto-applied resolution in a production setting

## Motivation

This project extends an OCR-based document intelligence tool I built in a professional context, applying the same "LLM + structured financial data" pattern to a retrieval-augmented, agentic workflow.
