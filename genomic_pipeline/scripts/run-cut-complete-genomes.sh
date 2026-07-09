#!/bin/bash
#$ -cwd
# error = Merged with joblog
#$ -o /path/to/scratch/checkv_output/logs/concat-log.$JOB_ID
#$ -j y
# Edit the line below to request the appropriate runtime and memory
# (or to add any other resource) as needed:
#$ -l h_rt=10:00:00,h_vmem=8G
# Add multiple cores/nodes as needed:
#$ -pe shared 2
# Email address to notify
#$ -M $USER@mail
#$ -m bea

# load the job environment:
. /u/local/Modules/default/init/modules.sh
module load anaconda3
# To see which versions of anaconda are available use: module av anaconda

# activate an already existing conda environment (CHANGE THE NAME OF THE ENVIRONMENT):
conda activate CONDAENV
# echo job info on joblog:
echo "Job $JOB_ID started on:   " "$(hostname -s)"
echo "Job $JOB_ID started on:   " "$(date)"
echo " "

while IFS= read -r line; do
    python cut_complete_genomes.py "$line"
    echo "Done with $line"
done < country_codes.txt

# echo job info on joblog:
echo "Job $JOB_ID ended on:   " "$(hostname -s)"
echo "Job $JOB_ID ended on:   " "$(date)"
echo " "
