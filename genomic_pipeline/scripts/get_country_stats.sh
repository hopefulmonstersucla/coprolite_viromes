#!/usr/bin/env bash

for dir in */; do
    # Check that quality_summary.tsv exists
    [ -f "${dir}/quality_summary.tsv" ] || continue

    # Get the country prefix (first 7 characters)
    country="${dir:0:7}"

    # Output file
    outfile="${country}_quality_summary.tsv"

    # Directory name without trailing slash
    dirname="${dir%/}"

    # If this is the first file for that country, copy header
    if [ ! -f "$outfile" ]; then
        head -n 1 "${dir}/quality_summary.tsv" > "$outfile"
    fi

    # Process all rows except the header
    # -F'\t' is required: without it awk splits on any whitespace, so
    # values containing spaces ("DTR (high-confidence)") are torn into
    # separate fields and empty fields collapse, shifting every column to
    # the right of the first such value.
    tail -n +2 "${dir}/quality_summary.tsv" | awk -F'\t' -v d="$dirname" 'BEGIN{OFS="\t"} { $1=d"_"$1; print }' >> "$outfile"
done
