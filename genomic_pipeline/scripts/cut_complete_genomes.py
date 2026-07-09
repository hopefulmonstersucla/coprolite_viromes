import pandas as pd
from Bio import SeqIO
import sys

if len(sys.argv) < 2:
    print("Usage: python cut_complete_genomes.py <country>")
    sys.exit(1)

country = sys.argv[1]

# Load sequence IDs into a set for O(1) lookup
seq_ids = pd.read_csv(f"{country}_complete_contigs.txt", header=None)
seq_ids_set = set(seq_ids[0])

# Track which IDs have been found
found_ids = set()

# Open output file in write mode
with open(f"{country}_genomes_complete_cut.fa", "w") as output_handle:
    
    # First pass: search proviruses (streaming)
    print("Searching proviruses...")
    with open(f"{country}_proviruses.fna", "r") as provirus_handle:
        for record in SeqIO.parse(provirus_handle, "fasta"):
            # Check if this record matches any of our target IDs
            for seq_id in seq_ids_set:
                check1 = seq_id + "_"
                check2 = seq_id + " "
                
                if check1 in record.id or check2 in record.id:
                    # Write immediately to output
                    SeqIO.write(record, output_handle, "fasta")
                    found_ids.add(seq_id)
                    print(f"Found provirus: {seq_id}")
                    break  # Move to next record once found
    
    # Second pass: search lytic viruses for any IDs not yet found (streaming)
    print("Searching lytic viruses for remaining IDs...")
    remaining_ids = seq_ids_set - found_ids
    
    if remaining_ids:
        with open(f"{country}_viruses.fna", "r") as virus_handle:
            for record in SeqIO.parse(virus_handle, "fasta"):
                if record.id in remaining_ids:
                    # Write immediately to output
                    SeqIO.write(record, output_handle, "fasta")
                    found_ids.add(record.id)
                    print(f"Found lytic virus: {record.id}")

# Report any missing sequences
missing_ids = seq_ids_set - found_ids
if missing_ids:
    print(f"\nWarning: {len(missing_ids)} sequences not found:")
    for seq_id in missing_ids:
        print(f"  Something went wrong with contig {seq_id}")
else:
    print(f"\nSuccess! All {len(seq_ids_set)} sequences found and written.")
