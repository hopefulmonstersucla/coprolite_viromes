import pandas as pd

# Load network node table
data_df = pd.read_csv("/path/to/vcontact2_output/genome_by_genome_overview.csv")
checkv_df = pd.read_csv("/path/to/quality_summary_cleaned.tsv", sep='\t')[['contig_id', 'provirus']]
# Annotate time period of each genome (leaving database genomes untouched)
for i in range(data_df.index.size):
  if "ind-" in data_df["Genome"][i]:
    data_df["Order"][i] = "Industrial"
    data_df["Family"][i] = "Industrial"
    data_df["Genus"][i] = "Industrial"
  elif "pre-" in data_df["Genome"][i]:
    data_df["Order"][i] = "Pre-Industrial"
    data_df["Family"][i] = "Pre-Industrial"
    data_df["Genus"][i] = "Pre-Industrial"
  elif "pal-" in data_df["Genome"][i]:
    data_df["Order"][i] = "Paleo"
    data_df["Family"][i] = "Paleo"
    data_df["Genus"][i] = "Paleo"

# Annotate lifestyle of each of our genomes (based on id marking by checkv)
merged = data_df.merge(checkv_df, left_on='Genome', right_on='contig_id', how='left').drop(columns='contig_id')
merged['Lifestyle'] = merged['provirus'].map({'Yes': 'Temperate', 'No': 'Lytic'})
merged = merged.drop(columns='provirus')
# Export edited network node table
merged.to_csv('/path/to/vcontact2_output/new_gbg_overview.csv', index=False)
