import argparse

import pandas as pd

PERIODS = ["Paleo", "Pre-Industrial", "Industrial"]

# Usage: python count_lifestyle.py --network new_gbg_overview.csv --output counts.csv
parser = argparse.ArgumentParser()
parser.add_argument("--network", required=True, help="annotated node table from annotate_network.py")
parser.add_argument("--output", required=True, help="lifestyle counts (CSV)")
parser.add_argument("--clustering-output", help="optional CSV of clustering rates per period")
args = parser.parse_args()

df = pd.read_csv(args.network)

# Filter for relevant Family values
ours = df[df["Family"].isin(PERIODS)].copy()
columns = [p for p in PERIODS if p in set(ours["Family"])]

# Count Lifestyle values per Family, one column per period
pivot = (
    ours.groupby(["Family", "Lifestyle"])
    .size()
    .reset_index(name="Count")
    .pivot(index="Lifestyle", columns="Family", values="Count")
    .reindex(columns=columns)
    .fillna(0)
    .astype(int)
)
pivot.to_csv(args.output)
print(pivot.to_string())
print(f"total: {len(ours)}")
print(f"Saved lifestyle counts to {args.output}")

# Report how many genomes in each period and lifestyle joined a viral cluster
if "VC Status" in ours.columns:
    ours["Clustered"] = ours["VC Status"].astype(str).str.startswith("Clustered")

    by_period = ours.groupby("Family")["Clustered"].agg(genomes="size", clustered="sum").reindex(columns)
    by_period["percent"] = (100 * by_period["clustered"] / by_period["genomes"]).round(1)
    print("\nClustering by period")
    print(by_period.to_string())

    by_life = ours.groupby("Lifestyle")["Clustered"].agg(genomes="size", clustered="sum")
    by_life["percent"] = (100 * by_life["clustered"] / by_life["genomes"]).round(1)
    print("\nClustering by lifestyle")
    print(by_life.to_string())

    if args.clustering_output:
        by_period.to_csv(args.clustering_output)
        print(f"Saved clustering rates to {args.clustering_output}")
