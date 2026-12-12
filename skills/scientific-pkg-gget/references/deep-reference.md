# gget — Deep Reference

Module catalogue, worked examples, reproducibility log format, and
review checklist behind the main skill. Use current upstream docs for
exact arguments — modules, flags, and the databases behind them change
over time: https://pachterlab.github.io/gget/ (updates page:
https://pachterlab.github.io/gget/en/updates.html), source
https://github.com/pachterlab/gget, paper
https://doi.org/10.1093/bioinformatics/btac836.

## 1. When to use, when not

Use for: finding Ensembl IDs, gene metadata, transcript details, or
sequences; quick BLAST/BLAT lookups without building a local pipeline;
reference genome links and annotations from Ensembl; protein
structure, pathway, cancer, expression, or disease-association
queries through one interface; a reproducible first-pass evidence log
before heavier tools (Biopython, Snakemake, Nextflow, BLAST+,
database-specific clients). Use a dedicated workflow instead when the
task needs regulated clinical interpretation, high-throughput
production pipelines, or fine-grained control over database versions
and local indexes. Results are database output, never clinical
interpretation — label them that way.

## 2. Installation

Clean, isolated Python environment:

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install --upgrade gget
gget --help
```

With uv: `uv venv`, activate, `uv pip install gget`. Before relying on
an older environment, upgrade gget and re-check module docs — upstream
databases change, and stale clients fail confusingly. Pin the version
for any analysis others must reproduce, and record it in the log.
Some modules need optional dependencies (installed via `gget setup`)
with narrower Python-version support than the core package; install
those in the isolated environment, never system-wide, and do not
assume every module works on every Python version.

## 3. Basic patterns and common workflow

CLI shape: `gget <module> [arguments] [options]`. Python shape:
`import gget; result = gget.search(["BRCA1"], species="human")`.
Prefer the Python API inside notebooks/pipelines (typed returns, no
shell parsing) and the CLI for one-off checks; log the exact call
either way. Workflow: (1) identify species, assembly, gene ID type,
and database needed — the same symbol exists in human and mouse, and
symbol vs Ensembl/Entrez vs transcript ID are different entities;
(2) check current module documentation / `gget <module> --help` for
arguments instead of guessing flags; (3) run a small query first;
(4) save output with an explicit filename and date, and parse from the
saved file so re-runs do not depend on live databases shifting;
(5) record module, version, arguments, and database assumptions.

## 4. Module catalogue (common first choices)

- `gget search` — find Ensembl IDs from search terms.
- `gget info` — metadata for Ensembl, UniProt, or related IDs.
- `gget seq` — nucleotide or amino-acid sequences.
- `gget ref` — reference genome download links.
- `gget blast` — quick BLAST query.
- `gget blat` — locate a sequence against supported assemblies.
- `gget muscle` — multiple sequence alignment.
- `gget diamond` — local sequence alignment against reference
  sequences.
- `gget alphafold`, `gget pdb` — protein-structure references.
- `gget enrichr` — enrichment; `gget opentargets` — target/disease
  associations; `gget archs4`, `gget bgee` — expression; `gget cbio`,
  `gget cosmic` — cancer data. Together these cover enrichment,
  target, expression, cancer, and disease-association exploration.

Resolve ambiguity with `search` before fetching sequences; preserve
identifiers exactly, including Ensembl/UniProt prefixes — a stripped
prefix is a different (or no) entity downstream.

## 5. Worked examples

```bash
gget search -s human brca1 dna repair -o brca1-search.json
gget info ENSG00000012048 -o brca1-info.json
gget seq ENSG00000012048 -o brca1-seq.fa
gget blast "MEEPQSDPSVEPPLSQETFSDLWKLLPEN" -l 10 -o blast-results.json
```

```python
import gget
genes = gget.search(["BRCA1", "DNA repair"], species="human")
info = gget.info(["ENSG00000012048"])
sequence = gget.seq("ENSG00000012048")
```

Sanity-check every result before downstream use: species, assembly/
genome build, strand, sequence length, and ID type all match
expectations. Wrong species or assembly silently produces
plausible-looking sequences — the most dangerous failure mode here.
Gene-symbol collisions and outdated aliases are resolved by going
through stable IDs, not by trusting the symbol. Batch and cache bulk
queries; upstream databases are shared infrastructure, so query
politely.

## 6. Reproducibility log

Include enough metadata to replay the query exactly:

| Date | gget version | Module | Query | Species/assembly | Output | Notes |
|---|---|---|---|---|---|---|
| 2026-05-11 | `gget --version` output | search | `BRCA1 DNA repair` | human | `brca1-search.json` | Docs checked before run |

Also record: Python version and environment manager; any optional
dependency installed through `gget setup`; database-specific
identifiers returned; output format (JSON, CSV, FASTA, DataFrame
export); failures resolved by upgrading gget. Enrichment results
additionally require the background gene set and multiple-testing
correction — without them p-values are uninterpretable, and hits are
hypotheses with FDR attached, not proof of mechanism. Report effect
size alongside significance.

## 7. Review checklist and verification gate

- gget version upgraded or verified, and recorded?
- Current upstream module docs checked before using arguments?
- Species and assembly explicit in query and log?
- Identifiers preserved exactly, prefixes included?
- Result labelled database output, not clinical interpretation?
- Query reproducible from the saved command or Python snippet, with
  raw output saved beside the analysis?
- Optional dependencies isolated in the project environment?
- Enrichment claims state background set, correction, effect size?

All yes = the lookup can be handed to another scientist and re-run
months later with the same result, or with differences attributable to
a named database/version change rather than mystery.
