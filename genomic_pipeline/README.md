# coprolites-genomic-pipeline

Scripts for identifying, extracting, and clustering viral genomes from
ancient and modern fecal metagenomes (paleofeces/coprolites, pre-industrial,
and industrial gut microbiome samples), built around
[CheckV](https://bitbucket.org/berkeleylab/CheckV), [Prodigal](https://github.com/hyattpd/Prodigal), and
[vConTACT2](https://bitbucket.org/MAVERICLab/vcontact2).

These scripts were run on the UCLA Hoffman2 SGE cluster against per-sample
assembly contigs that were already produced upstream (assembly + pyDamage
ancient-DNA filtering are not included here). Job scripts contain `#$ -l`,
`#$ -pe`, and `module load` directives specific to that cluster.

This code accompanies the preprint
[Karatas, Iter, et al. (2025), *Transitions in human gut viral communities
from ancient to industrialized societies*](https://doi.org/10.1101/2025.09.16.676446),
bioRxiv.

## Data

**These files were regenerated with CheckV's conservative host-trimming and
differ from the set described in the preprint — see
[Provenance of the current data](#provenance-of-the-current-data) before
using them.**

- `data/complete-phage-genomes.fa.gz` — the final set of complete phage
  genomes (2,191 sequences) recovered and pooled across all paleo/
  pre-industrial/industrial cohorts (the combined output of step 5 below);
  this is the input to gene calling and clustering (steps 8–9). Proviruses
  carry CheckV's `_1` suffix; free (lytic) genomes keep the plain contig ID.
- `data/complete-quality-summary.tsv` — the corresponding CheckV
  `quality_summary.tsv` rows (2,191), giving completeness, contamination,
  provirus status, and other CheckV quality metrics per contig, plus the two
  columns `add_metadata.py` appends: `Lifestyle` (Temperate/Lytic) and
  `Source` (cohort period). One row per sequence, so the table and the FASTA
  are 1:1.
Summary of the current set:

| | Paleo | Pre-Industrial | Industrial | Total |
| --- | ---: | ---: | ---: | ---: |
| Lytic | 30 | 1,275 | 481 | 1,786 |
| Temperate | 5 | 265 | 135 | 405 |
| **Total** | **35** | **1,540** | **616** | **2,191** |

The paleo column rests on 35 genomes, so proportions drawn from it are worth
very little on their own.

### Provenance of the current data

The genome set here is **not** the one the preprint reports, and the two
should not be mixed:

| Set | Complete genomes |
| --- | ---: |
| Preprint as published | 2,316 |
| Earlier revision of this repository | 3,260 |
| Current files in `data/` | 2,191 |

Two things changed. First, CheckV is now run with `--conservative-trimming`
(step 1), which uses a stricter host-boundary cutoff and so yields a smaller,
more conservative set. Second, the `pal-ENG` sample was dropped: it was
subsequently identified as dog stool rather than human, and it contributed
one complete genome.

Those two changes do not fully account for the difference, and the remaining
gap is unresolved. It is not explained by the trimming flag, the CheckV
version, the reference database, or the Diamond version: a controlled re-run
of 40 genomes (20 retained, 20 dropped) under CheckV 1.1.1 with database v1.5
returned `Complete` for all 40 under both conservative and default trimming
and under both Diamond 2.0.4 and 2.1.13. The leading hypothesis is that
genomes were lost in the per-cohort aggregation chain (steps 3, 6, 7) rather
than by CheckV itself — the column-misalignment bug fixed in
`get_country_stats.sh` is in exactly that chain. Treat the counts above as
provisional until that is settled.

## Pipeline order

1. **`run_checkv.sh`** (SGE array job) — runs `checkv end_to_end` on each
   sample's assembly contigs. Reads one assembly path per array task from a
   samplesheet (not included)
   and writes CheckV output (`quality_summary.tsv`, `proviruses.fna`,
   `viruses.fna`, `completeness.tsv`, `contamination.tsv`,
   `complete_genomes.tsv`) to `<sample>/` in the working directory.
   Requires a `checkv_env` conda environment and `$CHECKVDB` pointed at a
   local CheckV database (v1.5). Runs with `--conservative-trimming`, which
   applies CheckV's stricter host-boundary cutoff when trimming host regions
   off proviruses; this flag requires CheckV >= 1.1.0.

2. **`find_quality_summary.sh`** — diagnostic helper: scans sample
   directories for missing `quality_summary.tsv` (failed/incomplete CheckV
   runs) and appends them to a redo list.

3. **Aggregate per-sample CheckV output into per-cohort files**, prefixing
   sequence/contig IDs with the sample directory name so they stay unique
   once pooled:
   - **`get_country_stats.sh`** → `<cohort>_quality_summary.tsv`
   - **`get_country_proviruses.sh`** → `<cohort>_proviruses.fna`
   - **`get_country_viruses.sh`** → `<cohort>_viruses.fna`

4. **`get_best_contigs.sh`** — pulls contig IDs flagged `Complete` out of
   each `<cohort>_quality_summary.tsv` into `<cohort>_complete_contigs.txt`.

5. **Extract complete genome sequences** for those contig IDs out of the
   pooled provirus/virus FASTAs:
   - **`cut_complete_genomes.py`** (streams input, O(1) ID lookup) →
     `<cohort>_genomes_complete_cut.fa`
   - **`run-cut-complete-genomes.sh`** — SGE wrapper that runs
     `cut_complete_genomes.py` over every cohort listed in
     `country_codes.txt`.
   - **`concat-genomes.sh`** — alternate extraction path keyed off
     `<cohort>_best_contigs.txt` instead of the complete-contigs list,
     producing `<cohort>_best_genomes.fa`.

6. **`clean_tabs.sh`** — fixes ragged tab-delimited quality-summary files
   (`mar*fixed.tsv`) whose free-text columns (>14) contain extra tabs, by
   collapsing those trailing fields to single-space-delimited text. Produces
   `*_cleaned.tsv`.

7. **`add_metadata.py`** — combines every `*cleaned.tsv` in a folder into one
   table, and adds a `Lifestyle` column (`Temperate` if `provirus == Yes`,
   else `Lytic`) and a `Source` column (first 3 characters of `contig_id`).
   ```
   python add_metadata.py <input_folder> <output.tsv>
   ```

8. **`run_prodigal.sh`** — gene calling (`prodigal -p meta`) on a cohort's
   cut genome FASTA. `-s <cohort>` selects the input file
   (`<cohort>_genomes_complete_cut.fa`, from step 5); writes
   `gene_coords.gbk` and `proteins.faa`. Note this is standalone Prodigal
   2.6.3, not the pyrodigal-gv that CheckV uses internally: in `-p meta`
   Prodigal 2.6.3 considers translation tables 11 and 4 only, and the
   published protein set is consistent with that.

9. **`run-vcontact2.sh`** — builds the gene-to-genome map
   (`vcontact2_gene2genome`) from the Prodigal protein FASTA, then runs
   vConTACT2 (Diamond similarity search, MCL pre-clustering, ClusterONE
   clustering) against a ProkaryoticViralRefSeq211-Merged reference database
   to produce the genome similarity network
   (`genome_by_genome_overview.csv`).

10. **`annotate_network.py`** — labels each genome in
    `genome_by_genome_overview.csv` with its time period (Industrial /
    Pre-Industrial / Paleo, inferred from the `ind-`/`pre-`/`pal-` prefix)
    and lifestyle (Temperate/Lytic, by merging against the CheckV `provirus`
    column). Output: `new_gbg_overview.csv`.
    ```
    python annotate_network.py --network genome_by_genome_overview.csv \
        --checkv complete-quality-summary.tsv --output new_gbg_overview.csv
    ```
    vConTACT2 renames CheckV proviruses to `<contig_id>_1`, so those rows do
    not join against the CheckV `contig_id` column directly. Because contig
    IDs themselves end in `_<number>` (`k79_36720`), the script matches
    exactly first and strips a trailing `_<number>` only as a fallback; a
    blind strip would corrupt free-genome IDs. It aborts rather than writing
    a table with silently unannotated genomes.

11. **`count_lifestyle.py`** — tallies Lifestyle counts per time period from
    the annotated network table → `lifestyle_counts.csv`, and reports how
    many genomes in each period and lifestyle joined a viral cluster.
    ```
    python count_lifestyle.py --network new_gbg_overview.csv \
        --output lifestyle_counts.csv
    ```

12. **`Network-Permutation-May.ipynb`** — exploratory downstream notebook that
    uses the annotated vConTACT2 network and `.ntw` edge list to compare
    observed time-period edge-pair proportions against 1,000 randomized
    label-pair permutations.

    The null's label composition is derived from the loaded network. It was
    previously hardcoded (`Database 4478, Pre-Industrial 3353,
    Industrial 1586, Paleo 90`), and those counts disagreed with the
    notebook's own sanity-check cell, which reported `4482 / 2277 / 890 / 224`
    on the same run — so the null over-weighted Pre-Industrial and Industrial
    and under-weighted Paleo by roughly 2.5x. Any permutation result produced
    before this fix should be regenerated.

    Note the null pairs *nodes*, not edges, and preserves only the
    composition of period labels — not degree. Each permutation draws one
    pair per node, while the observed proportions come from every edge, so
    the null is more variable than the statistic it is compared against and
    the intervals are correspondingly conservative. Singletons carry no
    edges and so do not appear in the `.ntw` file or the null.

## Requirements

These are the versions pinned in `environment-checkv.yml`,
`environment-vcontact2.yml`, and `requirements.txt`. The CheckV environment
has changed since the original cluster run (see
[Provenance of the current data](#provenance-of-the-current-data)); the
vConTACT2 environment is unchanged from that run.

`environment-vcontact2.yml` is a resolved `conda env export` taken from the
cluster environment that produced the network, so it is a record of exactly
what ran rather than a minimal spec. Two consequences: it pins Linux-only
packages (`libgcc-ng`, `ld_impl_linux-64` and similar) and so will not solve
on macOS, and it carries the environment's incidental packages (BLAST, Perl,
Entrez Direct) alongside what vConTACT2 actually needs.

| Tool / package | Version | Used by | Install |
| --- | --- | --- | --- |
| [CheckV](https://bitbucket.org/berkeleylab/CheckV) | 1.1.1 | `run_checkv.sh` | `environment-checkv.yml` (conda env `checkv_env`) |
| CheckV database | v1.5 | `run_checkv.sh` | downloaded separately, path set via `$CHECKVDB` |
| Diamond (CheckV env) | 2.1.13 | bundled with CheckV | `environment-checkv.yml` |
| HMMER | 3.4 | bundled with CheckV | `environment-checkv.yml` |
| Python (CheckV env) | 3.13 | `run_checkv.sh` | `environment-checkv.yml` |
| pandas | >=2.1,<3 | `*.py` data-wrangling scripts | `requirements.txt` |
| numpy | >=1.23,<2 | `*.py` data-wrangling scripts | `requirements.txt` |
| biopython | 1.81 | `cut_complete_genomes*.py` | `requirements.txt` |
| Python (pandas/biopython env) | 3.12 | `run-cut-complete-genomes.sh` | `requirements.txt` |
| [Prodigal](https://github.com/hyattpd/Prodigal) | 2.6.3 | `run_prodigal.sh` | standalone binary, not via conda |
| [vConTACT2](https://bitbucket.org/MAVERICLab/vcontact2) | 0.11.3 | `run-vcontact2.sh` | `environment-vcontact2.yml` |
| Diamond (vConTACT2 env) | 0.9.24 | `run-vcontact2.sh` | `environment-vcontact2.yml` |
| MCL | 14.137 | `run-vcontact2.sh` (`--pcs-mode MCL`) | `environment-vcontact2.yml` |
| ClusterONE | 1.0 | `run-vcontact2.sh` (`--vcs-mode ClusterONE`) | standalone jar, not via conda |
| Python (vConTACT2 env) | 3.7.16 | `run-vcontact2.sh` | `environment-vcontact2.yml` |
| ProkaryoticViralRefSeq211-Merged | — | `run-vcontact2.sh` (`--db`) | vConTACT2 reference database, downloaded separately |

Note: vConTACT2 requires an old Diamond (0.9.x) and Python 3.7, while CheckV
uses a current Diamond (2.x) and Python 3.13 — keep them in separate conda
environments, as the original scripts do.

**The Diamond version is not incidental.** Diamond drives CheckV's AAI-based
completeness estimate, and 2.0.4 vs 2.1.13 is enough to shift a genome's
terminal-repeat confidence from medium to high — which decides whether it
qualifies as `Complete` at all. On a 9-genome control, 2.1.13 reproduced the
published completeness calls 9/9 while 2.0.4 matched 4/9. Pin it.

## Notes on portability

These were working/scratch-directory scripts, not a packaged pipeline:

- SGE/Hoffman2-specific scheduler directives and `module load` calls are
  baked into the `run_*.sh` job scripts.
- All absolute paths and email/usernames have been replaced with
  `/path/to/...` placeholders (or, inside each `run_*.sh`/`find_quality_summary.sh`
  script, variables under an `# === EDIT THESE FOR YOUR ENVIRONMENT ===`
  block near the top) — fill these in before running. Conda environment
  names (`CONDAENV`, `OLDENV`, `checkv_env`) are also placeholders/local
  names; rename to match your own environments (see Requirements above for
  what each one needs to contain).
- `country_codes.txt` (the list of cohort codes driving
  `run-cut-complete-genomes.sh`) is sample/run-specific; regenerate it for a
  new dataset. `country_codes.example.txt` shows the expected format/cohort
  codes from the original run.
- Raw and intermediate data (per-sample CheckV output, pooled per-cohort
  FASTAs/summaries, vConTACT2 intermediate tables and the `.ntw` edge list)
  is not included here, only the final pooled complete-genome FASTA, quality
  summary and annotated network node table in `data/` (see [Data](#data)
  above) and the scripts that produce/consume the rest. The `.ntw` edge list
  that `Network-Permutation-May.ipynb` expects is a vConTACT2 output (~28 MB
  for this dataset); regenerate it with step 9.
- `Network-Permutation-May.ipynb` has had its stored cell outputs cleared;
  they described an earlier genome set. Rerun it against the current `data/`
  to regenerate them.
