#!/usr/bin/env bash

for dir in */; do
    # Skip if viruses.fna doesn't exist
    [ -f "${dir}/viruses.fna" ] || continue

    # Country prefix (first 7 characters)
    country="${dir:0:7}"

    # Output file
    outfile="${country}_viruses.fna"

    # Directory name without trailing slash
    dirname="${dir%/}"

    # Modify headers and append to country file
    awk -v d="$dirname" '/^>/ {print ">"d"_"substr($0,2); next} {print}' "${dir}/viruses.fna" >> "$outfile"
done
