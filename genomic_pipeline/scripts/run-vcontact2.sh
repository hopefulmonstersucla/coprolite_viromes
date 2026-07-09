#!/bin/bash
#$ -cwd
# error = Merged with joblog
#$ -o /path/to/scratch/checkv_output/logs/vcontact2.$JOB_ID
#$ -j y
# Edit the line below to request the appropriate runtime and memory
# (or to add any other resource) as needed:
#$ -l h_rt=24:00:00,h_data=8G
# Add multiple cores/nodes as needed:
#$ -pe shared 8
# Email address to notify
#$ -M $USER
#$ -m bea

# echo job info on joblog:
echo "Job $JOB_ID started on:   " "$(hostname -s)"
echo "Job $JOB_ID started on:   " "$(date)"
echo " "

# load the job environment:
. /u/local/Modules/default/init/modules.sh
module load anaconda3
# To see which versions of anaconda are available use: module av anaconda

# activate an already existing conda environment (CHANGE THE NAME OF THE ENVIRONMENT):
conda activate OLDENV

# === EDIT THESE FOR YOUR ENVIRONMENT ===
pDir="/path/to/scratch/prodigal"
vDir="/path/to/scratch/vcontact2_output"
proteinFaa="${pDir}/proteins.faa"          # combined Prodigal protein FASTA for all genomes being clustered
proteinMap="${pDir}/protein_map.csv"
CLUSTERONE_JAR=/path/to/cluster_one-1.0.jar
# =========================================
mkdir -p "$vDir"

# Map Prodigal proteins back to their source genomes, then cluster genomes
# by shared protein content (Diamond similarity -> MCL pre-clustering ->
# ClusterONE) against the reference viral RefSeq database.
vcontact2_gene2genome -p "$proteinFaa" -o "$proteinMap" -s Prodigal-FAA
vcontact2 --raw-proteins "$proteinFaa" --rel-mode 'Diamond' --proteins-fp "$proteinMap" \
--db 'ProkaryoticViralRefSeq211-Merged' --output-dir "$vDir" --pcs-mode MCL \
--vcs-mode ClusterONE --c1-bin "$CLUSTERONE_JAR"

# echo job info on joblog:
echo "Job $JOB_ID ended on:   " "$(hostname -s)"
echo "Job $JOB_ID ended on:   " "$(date)"
echo " "
