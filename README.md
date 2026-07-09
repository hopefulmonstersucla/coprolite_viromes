# Project Coprolite Viromes

This repository contains project code across `metagenomic_pipeline/` and
`genomic_pipeline/`.

## Pipelines

- `metagenomic_pipeline/`: reads in public human gut metagenomic data, performs
  QC and host read removal, assembles contigs, identifies and annotates viral
  and phage sequences, and collects downstream counts.
- `genomic_pipeline/`: identifies complete viral genomes from assembled
  contigs, aggregates CheckV outputs, calls genes, clusters viral genomes, and
  annotates network, lifestyle, and downstream network permutation summaries.

## Citation

If you use this code or data, please cite:

> Karatas AL, Iter M, Kelman J, Leitman M, Rand A, Shahwan N, Bonver S,
> Falta NA, Fox MM, Fujimoto C, Gorham E, Jang Y, Khan M, Martin N, Morris R,
> Patton B, Potter S, Swope M, Tripathi I, Knowles B. Transitions in human
> gut viral communities from ancient to industrialized societies. bioRxiv
> 2025.09.16.676446; doi: https://doi.org/10.1101/2025.09.16.676446

See `CITATION.cff` for structured citation metadata.

## License

This project is available under the MIT license. Please review `LICENSE` for
the full license terms before using or redistributing this code.
