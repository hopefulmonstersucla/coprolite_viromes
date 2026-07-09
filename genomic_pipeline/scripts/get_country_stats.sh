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
    tail -n +2 "${dir}/quality_summary.tsv" | awk -v d="$dirname" 'BEGIN{OFS="\t"} { $1=d"_"$1; print }' >> "$outfile"
done
