#!/bin/bash
#$ -cwd
# error = Merged with joblog
#$ -o new_checkvlog.$JOB_ID.$TASK_ID.out
#$ -j y
# Edit the line below to request the appropriate runtime and memory
# (or to add any other resource) as needed:
#$ -l h_rt=10:00:00,h_data=4G
# Add multiple cores/nodes as needed:
#$ -pe shared 4
# Email address to notify
#$ -M $USER@mail
#$ -m bea
#$ -t 1-1   # edit to 1-N to match the number of lines in SAMPLESHEET

# echo job info on joblog:
echo "Job $JOB_ID started on:   " "$(hostname -s)"
echo "Job $JOB_ID started on:   " "$(date)"
echo " "

# === EDIT THESE FOR YOUR ENVIRONMENT ===
SAMPLESHEET=~/path/to/samplesheet.txt   # one assembly contig file path per line
OUTDIR=$SCRATCH/path/to/checkv_output
CHECKVDB_DIR=$HOME/path/to/checkv-db-v1.5
# =========================================

# read in sample from samplesheet based on array
FILE=$(sed -n "${SGE_TASK_ID}p" "$SAMPLESHEET")
DIR=$(dirname "$FILE")
SAMPLE=$(basename "$DIR" | sed 's/_assembly$//')

# load the job environment:
. /u/local/Modules/default/init/modules.sh
module load anaconda3
# To see which versions of anaconda are available use: module av anaconda

# activate an already existing conda environment (CHANGE THE NAME OF THE ENVIRONMENT):
conda activate checkv_env

export CHECKVDB="$CHECKVDB_DIR"
checkv end_to_end "$FILE" "$OUTDIR/${SAMPLE}" -t 16 --restart
rm -rf "$OUTDIR/${SAMPLE}/tmp"
# echo job info on joblog:
echo "Job $JOB_ID ended on:   " "$(hostname -s)"
echo "Job $JOB_ID ended on:   " "$(date)"
echo " "
