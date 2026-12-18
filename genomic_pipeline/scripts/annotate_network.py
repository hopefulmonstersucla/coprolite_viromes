import argparse
import re
import sys

import pandas as pd

PERIODS = {"ind": "Industrial", "pre": "Pre-Industrial", "pal": "Paleo"}
PERIOD_COLS = ["Order", "Family", "Genus"]
SUFFIX = re.compile(r"_\d+$")

# Usage: python annotate_network.py --network gbg.csv --checkv summary.tsv --output out.csv
parser = argparse.ArgumentParser()
parser.add_argument("--network", required=True, help="vConTACT2 genome_by_genome_overview.csv")
parser.add_argument("--checkv", required=True, help="CheckV quality summary (TSV)")
parser.add_argument("--output", required=True, help="annotated node table (CSV)")
args = parser.parse_args()

net = pd.read_csv(args.network)
checkv = pd.read_csv(args.checkv, sep="\t")

missing = {"contig_id", "provirus"} - set(checkv.columns)
if missing:
    sys.exit(f"CheckV table is missing column(s): {', '.join(sorted(missing))}")

checkv = checkv[["contig_id", "provirus"]].drop_duplicates()
known = set(checkv["contig_id"])

# Map network names back to CheckV contig_ids. vConTACT2 renames proviruses to
# <contig_id>_1, but contig ids end in _<number> themselves, so match exactly
# first and only strip a trailing _<number> as a fallback.
net["core_id"] = [
    g if g in known else (SUFFIX.sub("", g) if SUFFIX.sub("", g) in known else g)
    for g in net["Genome"]
]

# Annotate time period of each genome (leaving database genomes untouched)
ours = pd.Series(False, index=net.index)
for prefix, label in PERIODS.items():
    hit = net["Genome"].str.startswith(f"{prefix}-")
    net.loc[hit, PERIOD_COLS] = label
    ours |= hit

# Annotate lifestyle of each of our genomes (based on id marking by checkv)
merged = net.merge(checkv, left_on="core_id", right_on="contig_id", how="left")
merged["Lifestyle"] = merged["provirus"].map({"Yes": "Temperate", "No": "Lytic"})
merged = merged.drop(columns=["contig_id", "provirus", "core_id"])

# Refuse to write a table with silently unannotated genomes
n_ours = int(ours.sum())
annotated = merged.loc[ours.values, "Lifestyle"].notna().sum()
print(f"network rows: {len(merged)} ({n_ours} ours, {len(merged) - n_ours} reference)")
print(merged.loc[ours.values, "Lifestyle"].value_counts(dropna=False).to_string())
if annotated != n_ours:
    sys.exit(f"ERROR: {n_ours - annotated} of our genomes did not join to CheckV")

# Export edited network node table
merged.to_csv(args.output, index=False)
print(f"wrote {args.output}")
