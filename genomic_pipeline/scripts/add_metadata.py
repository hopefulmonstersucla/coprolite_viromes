import pandas as pd
import glob
import sys
import os

# Usage: python combine_add_lifestyle.py /path/to/folder output.tsv
input_folder = sys.argv[1]
output_file = sys.argv[2]

# Get all TSV files in folder
tsv_files = sorted(glob.glob(os.path.join(input_folder, "*cleaned.tsv")))

if not tsv_files:
    sys.exit(f"No TSV files found in {input_folder}")

# Read and concatenate
df_list = [pd.read_csv(f, sep='\t') for f in tsv_files]
combined = pd.concat(df_list, ignore_index=True)

# Add 'Lifestyle' column
combined['Lifestyle'] = combined['provirus'].apply(
    lambda x: 'Temperate' if str(x).strip().lower() == 'yes' else 'Lytic'
)

# Add 'Source' column (first 3 characters of 'contig_id')
combined['Source'] = combined['contig_id'].astype(str).str[:3]

# Write output TSV
combined.to_csv(output_file, sep='\t', index=False)

print(f"Combined {len(tsv_files)} files and wrote to {output_file}")
