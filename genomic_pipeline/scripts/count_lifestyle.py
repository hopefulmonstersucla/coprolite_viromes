import pandas as pd

# --- Input and output file paths ---
input_csv = "/path/to/vcontact2_output/new_gbg_overview.csv"        # change this to your input file name
output_csv = "/path/to/vcontact2_output/lifestyle_counts.csv"

# --- Load data ---
df = pd.read_csv(input_csv)

# --- Filter for relevant Family values ---
families = ["Pre-Industrial", "Industrial", "Paleo"]
df_filtered = df[df["Family"].isin(families)]

# --- Count Lifestyle values per Family ---
counts = (
    df_filtered.groupby(["Family", "Lifestyle"])
    .size()
    .reset_index(name="Count")
)

# --- Pivot so each Family has counts for each Lifestyle ---
pivot = counts.pivot(index="Lifestyle", columns="Family", values="Count").fillna(0).astype(int)

# --- Save to new CSV ---
pivot.to_csv(output_csv)

print(f"Saved lifestyle counts to {output_csv}")
