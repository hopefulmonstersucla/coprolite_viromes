#!/bin/bash

for summary in *quality_summary.tsv; do
	# cohort code is the fixed-width "<period>-<COUNTRY>" prefix, e.g. ind-CHN
	country="${summary:0:7}"
	grep -E "Complete" "${summary}" | cut -f 1 > "${country}_complete_contigs.txt"
done
