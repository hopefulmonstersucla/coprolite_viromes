#!/bin/bash
# For each cohort's best_contigs.txt, pull the matching FASTA record
# (header + sequence line) out of every <cohort>*.fna file.
for best in pal-*F_best_contigs.txt; do
    code=${best%%_best_contigs.txt}
    out="${code}_best_genomes.fa"
    : > "$out"

    while IFS= read -r contig; do
        grep -F -h -A 1 --no-group-separator "$contig" "${code}"*.fna >> "$out"
    done < "$best"
done
