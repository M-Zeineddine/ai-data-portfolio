# ECE M2 · PostgreSQL subject 5, use case 1

Find the Legal Entity Identifier (LEI) intended by a hand-typed company name. Source: ECE Paris, *M2 Mini-projects – Open version (English)*, Brief 5, and `sujet5_pg-texte_EN.zip`, `donnees/jeuA`. The brief describes 100,000 entities. The supplied extract imports 14,229 entities and 1,000 labelled queries. This project uses both dataset A CSVs as supplied.

## Replay from an empty database

You need a running PostgreSQL instance, the `psql` and `createdb` clients, and permission to create a database and install `pg_trgm` and `unaccent`. On Windows, add the PostgreSQL installation's `bin` folder to PATH or use full paths to the executables. Use your own PostgreSQL login. If a password is required, the client can prompt. Confirm both extension names appear in `pg_available_extensions` or run the setup and check its `\dx` output. If an extension control file is missing, install the matching contrib components or tell the instructor.

Open a terminal in the extracted folder containing `run.sql`. Use a fresh database name. The setup stops if the project schema already exists.

```sh
createdb -h localhost -U postgres lei_m2
psql -X -h localhost -U postgres -d lei_m2 -f run.sql -o evidence/replay.txt
```

The run writes `evidence/replay.txt` and replaces `evidence/predictions.csv`. Keep a copy of the bundled predictions before rerunning if you want to compare. For a live demo after setup from the same folder:

```sh
psql -X -h localhost -U postgres -d lei_m2 -f demo.sql
```

## From names to one answer

1. A legal entity row holds the LEI, name, city and country. A query row holds the typed text and expected LEI. The expected LEI is used only for scoring and checking the import.
2. Both methods remove accents, lowercase and convert runs of punctuation or whitespace into one space. We store the cleaned values as plain text during import. This makes the index independent of the volatility of `unaccent`. If names or normalization rules change, recompute the cleaned values before searching.
3. Exact matching asks for equality between cleaned names. Trigram matching compares overlapping three-character fragments. The `%` operator filters candidates at the session threshold of 0.30. The query sorts candidates by descending `similarity()` and then by LEI, and returns the first one. LEI order makes ties reproducible.
4. We compare the returned LEI to the expected LEI for every test row. Wrong and missing results both count against accuracy.

## Accuracy on the supplied 1,000 queries

| Method | Correct | Wrong LEI | No match | Top-1 accuracy |
|---|---:|---:|---:|---:|
| Normalized exact | 124 | 2 | 874 | 12.40% |
| Trigram, threshold 0.30 | 872 | 81 | 47 | 87.20% |

Trigrams improved top-1 accuracy by 74.8 percentage points. For `NET ZERO 20550`, exact lookup returned no row and fuzzy lookup returned `NET ZERO 2050`, LEI `969500903YW4AJX7CF95`, with similarity 0.8125. For `OSTAA PARIS`, fuzzy lookup returned `OASYS PARIS` instead of the expected `OSTARA`. The dataset contains 57 normalized-name keys shared by multiple entities. The LEI tie-break is arbitrary from a business perspective.

## Index benchmark

Same fuzzy top-1 query and threshold for the demo typo. The exact-match B-tree already existed in both conditions. One warm-up per condition, three measured executions, default planner settings. Times are server execution times from `EXPLAIN (ANALYZE, BUFFERS)` in milliseconds.

| Condition | Run 1 | Run 2 | Run 3 | Median |
|---|---:|---:|---:|---:|
| Before GIN | 41.691 | 41.637 | 41.755 | 41.691 |
| After GIN | 0.141 | 0.151 | 0.175 | 0.151 |

The measured median ratio was about 276×. GIN occupied 1,204,224 bytes (1,176 KiB). PostgreSQL switched from a sequential scan to a bitmap index scan and heap recheck. GIN speeds up the candidate filter. The remaining candidates still need sorting. The before plan also evaluates the stable normalization expression in its row filter, so the ratio describes this complete query plan. Query selectivity, cache, hardware, PostgreSQL version and expression evaluation affect timings. This is a warm-cache demonstration for one input, with accuracy evaluated across all 1,000. The supplied labelled queries each have an intended LEI, so there is no measurement of behavior on inputs with no valid entity. A similarity score is a text resemblance score and should be validated before using it for automatic linking.

## Evidence

- `evidence/postgresql.txt` and `evidence/postgresql-stderr.txt` are the captured PostgreSQL 19.0 backend output and diagnostics from 8 December 2026 on Windows. The local client connection timed out, so the measured run used PostgreSQL's native single-user mode. For that run the psql includes and variables were expanded and the CSV commands translated to server-side COPY. The SQL, data and measurement sequence were the same.
- `evidence/predictions.csv` contains one row per supplied test query. Empty cells indicate no prediction. `run.sql` reports example misses and the six execution plans.
- `ORAL.md` is a seven-minute run of show and practice Q&A. Replace the proposed speaking allocation with your real names and verified contributions before presenting.

