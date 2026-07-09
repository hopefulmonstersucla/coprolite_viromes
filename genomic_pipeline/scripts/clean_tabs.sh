#!/bin/bash
# CheckV's free-text columns (15+, e.g. warnings) can contain embedded tabs
# that break column alignment; collapse those trailing fields to spaces.
for f in mar*fixed.tsv; do
    awk -F'\t' '{
        OFS="\t";
        out = $1;
        for (i = 2; i <= NF; i++) {
            if (i <= 14) out = out OFS $i;
            else out = out " " $i;
        }
        print out;
    }' "$f" > "${f%.tsv}_cleaned.tsv"
done
