#!/bin/bash
# Finds sample dirs whose CheckV run never produced quality_summary.tsv
# (failed/incomplete jobs) and queues them for rerun.

# === EDIT THESE FOR YOUR ENVIRONMENT ===
ALL_CONTIG_PATHS=~/path/to/all_contig_paths.txt   # full samplesheet (one assembly path per line)
REDO_LIST=~/path/to/samples_redo.txt              # output: samples missing CheckV results
# =========================================

for d in */; do
    sample="${d%/}"
    if [ ! -f "${sample}/quality_summary.tsv" ]; then
        echo "$sample"
        grep "$sample" "$ALL_CONTIG_PATHS" >> "$REDO_LIST"
    fi
done
