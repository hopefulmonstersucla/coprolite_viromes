#!/bin/bash
#$ -cwd
# error = Merged with joblog
#$ -o /path/to/scratch/prodigal/logs/pv_log.$JOB_ID
#$ -j y
# Edit the line below to request the appropriate runtime and memory
# (or to add any other resource) as needed:
#$ -l h_rt=12:00:00,h_data=16G
# Add multiple cores/nodes as needed:
#$ -pe shared 2
# Email address to notify
#$ -M $USER@mail
#$ -m bea

# echo job info on joblog:
echo "Job $JOB_ID started on:   " "$(hostname -s)"
echo "Job $JOB_ID started on:   " "$(date)"
echo " "

# read in arguments by flag and assign them to variables
while getopts "s:" opt; do
  case $opt in
    s) sample_code="$OPTARG";;
    *) echo "Unknown option: -$opt" >&2; exit 1;;
  esac
done

# load the job environment:
. /u/local/Modules/default/init/modules.sh
module load anaconda3
# To see which versions of anaconda are available use: module av anaconda

# activate an already existing conda environment (CHANGE THE NAME OF THE ENVIRONMENT):
conda activate OLDENV

# === EDIT THESE FOR YOUR ENVIRONMENT ===
PRODIGAL_BIN=/path/to/prodigal   # Prodigal v2.6.3 binary
pDir="/path/to/scratch/prodigal/$sample_code"
# =========================================
mkdir -p "$pDir"

# -p meta: metagenomic mode (handles mixed/short contigs without training a model)
# Input is the cut complete-genome FASTA produced by cut_complete_genomes.py
# (step 5). Point GENOME_FA at <cohort>_best_genomes.fa instead if you took
# the concat-genomes.sh path.
GENOME_FA="${sample_code}_genomes_complete_cut.fa"
if [ ! -f "$GENOME_FA" ]; then
    echo "ERROR: input FASTA not found: $GENOME_FA" >&2
    exit 1
fi

"$PRODIGAL_BIN" -i "$GENOME_FA" -o "${pDir}/gene_coords.gbk" -a "${pDir}/proteins.faa" -p meta

# echo job info on joblog:
echo "Job $JOB_ID ended on:   " "$(hostname -s)"
echo "Job $JOB_ID ended on:   " "$(date)"
echo " "
