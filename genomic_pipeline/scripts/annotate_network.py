#!/usr/bin/env python3
"""Annotate a vConTACT2 genome_by_genome_overview.csv with time period and lifestyle.

Replaces genomic_pipeline/scripts/annotate_network.py. Changes from that version:

  * Paths are arguments, not hardcoded placeholders.
  * Uses vectorised .loc assignment instead of chained assignment
    (``df["Order"][i] = ...``), which is a no-op on pandas >= 3.
  * Handles vConTACT2's provirus suffix. CheckV writes proviral sequences as
    ``<contig_id>_1``, so those genomes do not join against the CheckV
    ``contig_id`` column directly and the old script silently left all of them
    with a blank Lifestyle. Contig IDs end in ``_<number>`` themselves
    (``k79_36720``), so we match exactly first and only strip a trailing
    ``_<number>`` when the full ID is unknown to CheckV.
  * Fails loudly if any of our genomes end up unannotated.
"""

import argparse
import re
import sys

import pandas as pd

PERIODS = {"ind": "Industrial", "pre": "Pre-Industrial", "pal": "Paleo"}
PERIOD_COLS = ["Order", "Family", "Genus"]
SUFFIX = re.compile(r"_\d+$")


def parse_args():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--network", required=True,
                   help="vConTACT2 genome_by_genome_overview.csv")
    p.add_argument("--checkv", required=True,
                   help="CheckV quality summary (TSV) for our genomes")
    p.add_argument("--output", required=True, help="annotated node table (CSV)")
    return p.parse_args()


def core_ids(genomes, known):
    """Map network genome names back to CheckV contig_ids.

    Exact match wins; otherwise strip one trailing ``_<number>`` (vConTACT2's
    rendering of a CheckV provirus) and try again. Anything still unmatched is
    returned unchanged and will simply not join.
    """
    out = []
    for g in genomes:
        if g in known:
            out.append(g)
            continue
        stripped = SUFFIX.sub("", g)
        out.append(stripped if stripped in known else g)
    return out


def main():
    args = parse_args()

    net = pd.read_csv(args.network)
    checkv = pd.read_csv(args.checkv, sep="\t")

    missing = {"contig_id", "provirus"} - set(checkv.columns)
    if missing:
        sys.exit(f"CheckV table is missing column(s): {', '.join(sorted(missing))}")

    checkv = checkv[["contig_id", "provirus"]].drop_duplicates()
    known = set(checkv["contig_id"])

    net["core_id"] = core_ids(net["Genome"], known)

    # Time period, from the cohort prefix. Reference genomes keep their real
    # taxonomy and are left untouched.
    ours = pd.Series(False, index=net.index)
    for prefix, label in PERIODS.items():
        hit = net["Genome"].str.startswith(f"{prefix}-")
        net.loc[hit, PERIOD_COLS] = label
        ours |= hit

    # Lifestyle, from CheckV's provirus call.
    merged = net.merge(checkv, left_on="core_id", right_on="contig_id", how="left")
    merged["Lifestyle"] = merged["provirus"].map({"Yes": "Temperate", "No": "Lytic"})
    merged = merged.drop(columns=["contig_id", "provirus", "core_id"])

    # Report, and refuse to write a table with silently unannotated genomes.
    n_ours = int(ours.sum())
    annotated = merged.loc[ours.values, "Lifestyle"].notna().sum()
    print(f"network rows            : {len(merged)}")
    print(f"  ours                  : {n_ours}")
    print(f"  reference             : {len(merged) - n_ours}")
    print(f"  ours with a Lifestyle : {annotated}")
    counts = merged.loc[ours.values, "Lifestyle"].value_counts(dropna=False)
    for label, n in counts.items():
        print(f"    {label}: {n}")

    if annotated != n_ours:
        sys.exit(f"ERROR: {n_ours - annotated} of our genomes did not join to CheckV")

    unused = known - set(net["core_id"])
    if unused:
        print(f"note: {len(unused)} CheckV genomes absent from the network")

    merged.to_csv(args.output, index=False)
    print(f"wrote {args.output}")


if __name__ == "__main__":
    main()
