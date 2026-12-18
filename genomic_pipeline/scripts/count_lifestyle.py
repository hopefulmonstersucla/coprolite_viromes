#!/usr/bin/env python3
"""Count lifestyles per time period from an annotated vConTACT2 node table.

Replaces genomic_pipeline/scripts/count_lifestyle.py. Changes from that version:

  * Paths are arguments, not hardcoded placeholders.
  * Reports clustering status alongside the counts, so a period's numbers can
    be read against how many of its genomes actually joined a viral cluster.
"""

import argparse

import pandas as pd

PERIODS = ["Paleo", "Pre-Industrial", "Industrial"]


def parse_args():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--network", required=True,
                   help="annotated node table from annotate_network.py")
    p.add_argument("--output", required=True, help="lifestyle counts (CSV)")
    p.add_argument("--clustering-output",
                   help="optional CSV of clustered/unclustered counts per period")
    return p.parse_args()


def main():
    args = parse_args()
    df = pd.read_csv(args.network)

    ours = df[df["Family"].isin(PERIODS)].copy()

    pivot = (
        ours.groupby(["Family", "Lifestyle"])
        .size()
        .reset_index(name="Count")
        .pivot(index="Lifestyle", columns="Family", values="Count")
        .reindex(columns=[p for p in PERIODS if p in set(ours["Family"])])
        .fillna(0)
        .astype(int)
    )
    pivot.to_csv(args.output)
    print("Lifestyle by period")
    print(pivot.to_string())
    print(f"total: {len(ours)}")
    print(f"Saved lifestyle counts to {args.output}")

    if "VC Status" in ours.columns:
        ours["Clustered"] = ours["VC Status"].astype(str).str.startswith("Clustered")
        rate = (
            ours.groupby("Family")["Clustered"]
            .agg(genomes="size", clustered="sum")
            .reindex([p for p in PERIODS if p in set(ours["Family"])])
        )
        rate["percent"] = (100 * rate["clustered"] / rate["genomes"]).round(1)
        print()
        print("Clustering by period")
        print(rate.to_string())

        by_life = (
            ours.groupby("Lifestyle")["Clustered"]
            .agg(genomes="size", clustered="sum")
        )
        by_life["percent"] = (100 * by_life["clustered"] / by_life["genomes"]).round(1)
        print()
        print("Clustering by lifestyle")
        print(by_life.to_string())

        if args.clustering_output:
            rate.to_csv(args.clustering_output)
            print(f"Saved clustering rates to {args.clustering_output}")


if __name__ == "__main__":
    main()
