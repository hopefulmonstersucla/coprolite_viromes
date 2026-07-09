#!/usr/bin/env bash

for dir in */; do
    # Skip if proviruses.fna doesn't exist
    [ -f "${dir}/proviruses.fna" ] || continue

    # Country prefix (first 7 characters)
    country="${dir:0:7}"

    # Output file
    outfile="${country}_proviruses.fna"

    # Directory name without trailing slash
    dirname="${dir%/}"

    # Modify headers and append to country file
    awk -v d="$dirname" '/^>/ {print ">"d"_"substr($0,2); next} {print}' "${dir}/proviruses.fna" >> "$outfile"
done
