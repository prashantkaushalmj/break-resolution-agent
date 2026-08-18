"""
Generates a synthetic dataset of reconciliation break records for the
AI Break Resolution Agent project. All data is fake (Faker-generated) --
no real account, client, or trade data is used anywhere in this project.
"""

import random
import pandas as pd
from faker import Faker

fake = Faker()
Faker.seed(42)
random.seed(42)

# Break categories and their typical (but varied) resolutions
CATEGORY_RESOLUTIONS = {
    "Timing Difference": [
        "Auto-resolved on next overnight sync cycle",
        "Break cleared once custodian confirmation posted next day",
        "Resolved after settlement date rollover, no action needed",
    ],
    "Data Entry Error": [
        "Corrected quantity field, manual override applied",
        "Fixed account ID typo, re-ran reconciliation",
        "Updated trade price to match confirm, manual correction",
    ],
    "System Sync Failure": [
        "Re-ran sync job between System A and System B",
        "Escalated to IT, feed connector restarted",
        "Manually re-triggered batch job after feed outage",
    ],
    "Corporate Action Mismatch": [
        "Applied dividend adjustment, recalculated position",
        "Updated position for stock split, break cleared",
        "Corporate action processed manually, reconciled",
    ],
    "Missing Confirmation": [
        "Requested confirmation from counterparty, received and matched",
        "Followed up with custodian, confirmation received next day",
        "Escalated to operations desk for manual confirmation chase",
    ],
    "FX Mismatch": [
        "Updated FX rate from source feed, break cleared",
        "Corrected currency conversion, re-ran valuation",
        "Applied correct settlement-date FX rate manually",
    ],
}

# Varied description templates per category so embeddings have real signal
# to differentiate on (not just template boilerplate)
DESCRIPTION_TEMPLATES = {
    "Timing Difference": [
        "Trade booked in System A on {date} but not yet reflected in System B as of reconciliation run.",
        "Position break due to System B lagging System A by one settlement cycle.",
        "Break appears due to timing gap between trade capture and downstream system update.",
    ],
    "Data Entry Error": [
        "Quantity in System A ({qty1}) does not match System B ({qty2}) for the same trade ID -- likely manual entry error.",
        "Account ID mismatch between systems suggests a data entry typo during trade capture.",
        "Price field mismatch of {amt} between source and target systems, inconsistent with market data.",
    ],
    "System Sync Failure": [
        "Feed between System A and System B did not run as scheduled, causing stale data in downstream system.",
        "Batch sync job failed overnight, resulting in unmatched records across both systems.",
        "Integration connector timeout caused partial data load, break flagged in reconciliation.",
    ],
    "Corporate Action Mismatch": [
        "Position discrepancy following a dividend event not yet applied in one of the two systems.",
        "Stock split adjustment reflected in System A but pending in System B.",
        "Corporate action processing delay caused a temporary quantity mismatch.",
    ],
    "Missing Confirmation": [
        "Trade confirmation not yet received from counterparty, break remains open pending response.",
        "No matching confirmation on file for this settlement, awaiting custodian response.",
        "Break flagged due to unconfirmed trade past expected confirmation window.",
    ],
    "FX Mismatch": [
        "Currency conversion discrepancy of {amt} between systems using different FX rate sources.",
        "FX rate applied does not match settlement-date rate, causing valuation break.",
        "Cross-currency trade shows mismatch due to stale FX rate in one system.",
    ],
}

MISMATCH_FIELDS = ["quantity", "price", "settlement_date", "currency", "account_id"]


def generate_dataset(n=400):
    rows = []
    categories = list(CATEGORY_RESOLUTIONS.keys())

    for i in range(n):
        category = random.choice(categories)
        template = random.choice(DESCRIPTION_TEMPLATES[category])
        description = template.format(
            date=fake.date_this_year(),
            qty1=random.randint(100, 5000),
            qty2=random.randint(100, 5000),
            amt=f"${random.randint(50, 20000):,}",
        )
        resolution = random.choice(CATEGORY_RESOLUTIONS[category])

        rows.append({
            "break_id": f"BRK{1000 + i}",
            "account_id": fake.bothify(text="ACC-????-####").upper(),
            "trade_id": fake.bothify(text="TRD-????-####").upper(),
            "mismatch_field": random.choice(MISMATCH_FIELDS),
            "break_category": category,
            "description": description,
            "resolution_taken": resolution,
            "date_logged": fake.date_this_year().isoformat(),
        })

    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = generate_dataset(400)
    df.to_csv("data/breaks_dataset.csv", index=False)
    print(f"Generated {len(df)} synthetic break records -> data/breaks_dataset.csv")
    print(df["break_category"].value_counts())
