---
name: scientific-pkg-gget
description: Use the gget CLI/Python package for quick genomic lookups — gene and transcript information, sequences, BLAST-style searches, enrichment checks, and reference-database queries — with reproducible evidence logs. Use for fast bioinformatics lookups across genomic databases without writing bespoke API clients.
---

# gget: Genomic Lookups

## What it is for
gget wraps many genomic reference databases behind one CLI and Python API, so common lookups (gene info, sequences, homologs, enrichment) take one command instead of a new API client each time. Documentation: `https://pachterlab.github.io/gget/` — check it for current module names and options; databases and flags evolve.

## Setup
Install in an isolated environment (`pip install gget` in a venv/conda env), record the version (`gget --version` or package metadata) in your log, and confirm network access to the upstream databases. Pin the version for any analysis others must reproduce.

## Workflow
1. **Identify the entity precisely.** Gene symbol vs Ensembl/Entrez id vs transcript id; species matters — the same symbol exists in human and mouse. Resolve ambiguity first (search module) before fetching sequences.
2. **Query with the narrowest module** for the job: info/search for metadata, sequence retrieval for FASTA, BLAST-style search for similarity, enrichment for gene-list over-representation, homolog/ortholog lookup for cross-species work. Run `gget <module> --help` rather than guessing flags.
3. **Save raw output** (JSON/FASTA/CSV) beside your analysis; parse from the saved file so re-runs do not depend on live databases changing under you.
4. **Sanity-check results:** species, assembly/genome build, strand, sequence length, and id type all match expectations before downstream use.

## Python use
The same modules are importable for notebooks/pipelines; prefer the Python API inside analysis code (typed returns, no shell parsing) and the CLI for one-off checks. Either way, log the exact call.

## Reproducibility log
Per lookup: date, gget version, module + arguments (or Python call), upstream database if selectable, genome build/species, output file, and result count/ids. Enrichment results additionally need the background gene set and multiple-testing correction used — without them the p-values are uninterpretable.

## Pitfalls
- Wrong species or assembly silently producing plausible-looking sequences.
- Gene-symbol collisions and outdated aliases; resolve to stable ids.
- Treating enrichment hits as proof of mechanism; they are hypotheses with FDR attached.
- Unpinned versions and live re-queries making results irreproducible months later.
- Bulk querying upstream databases impolitely; batch and cache.

## Verification gate
- Ids resolve and species/build verified on the returned records.
- Raw outputs saved; log suffices to re-run the lookup.
- Enrichment claims state background set, correction, and effect size, not p-values alone.

## Deep reference

See `references/deep-reference.md` for worked examples, decision tables, edge cases, and verification procedures that expand this skill.
