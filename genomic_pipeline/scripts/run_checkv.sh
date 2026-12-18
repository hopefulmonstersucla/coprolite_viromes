#!/bin/bash
#$ -cwd
# error = Merged with joblog
#$ -o new_checkvlog.$JOB_ID.$TASK_ID.out
#$ -j y
# Edit the line below to request the appropriate runtime and memory
# (or to add any other resource) as needed:
#$ -l h_rt=10:00:00,h_data=4G
# Add multiple cores/nodes as needed:
#$ -pe shared 8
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
# --conservative-trimming applies the stricter host-boundary cutoff when
# trimming host regions off proviruses (delta 1.4, vs 1.285 by default).
# It requires CheckV >= 1.1.0; on 1.0.x the flag does not exist and the run
# will fail with an unrecognised-argument error.
#
# Thread count follows the core request above ($NSLOTS under SGE) rather than
# being hardcoded, so the two cannot drift apart.
checkv end_to_end "$FILE" "$OUTDIR/${SAMPLE}" -t "${NSLOTS:-8}" --conservative-trimming

# Intermediates under <out>/tmp let an interrupted run resume where it left
# off; deleting them unconditionally (as this script used to) forces every
# retry to start from scratch. Set CLEAN_TMP=1 if scratch quota is tight.
#
# Because intermediates are now kept, add --restart to the command above when
# re-running a sample after changing the database or any CheckV setting --
# otherwise stale intermediates are reused and the output silently mixes the
# old and new configurations.
if [ "${CLEAN_TMP:-0}" = "1" ]; then
    rm -rf "$OUTDIR/${SAMPLE}/tmp"
fi
# echo job info on joblog:
echo "Job $JOB_ID ended on:   " "$(hostname -s)"
echo "Job $JOB_ID ended on:   " "$(date)"
echo " "
