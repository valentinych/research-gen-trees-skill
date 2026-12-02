# Case files and quality checks

## Working files

For an ongoing case, use the existing location or create a case outside the skill directory. Keep source data private. For a single transcription or short lookup, use the smallest record that preserves the locator.

To start a new structured case from the installed skill directory:

```sh
python3 scripts/init_case.py --case-dir /path/to/private-case --research-question "Who were the parents named in the marriage record?"
```

The starter creates registers and a revisable report. Keep stable IDs once assigned.

| File | What it records |
| --- | --- |
| `person-register.csv` | Resolved identities and separate candidates with original and variant names, time and place. |
| `artifact-register.csv` | Source, exact locator, access, transcription, provenance and independence group. |
| `claims-register.csv` | Assertions, supporting and conflicting evidence, and the next check. |
| `relationship-register.csv` | Each family edge, type, support and status. |
| `search-log.csv` | Checked coverage, outcomes, inaccessible ranges and date of access. |
| `research-state.md` | Outstanding checks and where to resume. Link to the registers for details. |

Where a source file can be retained, keep an original and reference any working derivative. A SHA-256 from `scripts/hash_artifact.py` identifies exact bytes. It does not establish historical authenticity or independent provenance.

The optional `scripts/table_index.py` searches a local CSV, TSV or XLSX by named columns and spelling variants. Check its `--help`. A row match is a locator until the source is assessed. The optional `scripts/register_search.py` appends compatible structured search results to case registers. Use on a case copy when input shape or coverage is uncertain.

## Verify the work

- **Define an observable outcome.** For a parent search, the question is what identifies this parent in which source. For an import, the checks are what should change, which source references must survive and what should remain when the same input is reapplied.
- **Diagnose from one example.** Reproduce the observed error on the smallest useful record, such as a date swapped between adjacent people. Compare with a separately verified reading. After the fix, rerun the same example and then a representative sample of the batch.
- **Review in two passes.** Check evidence quality and identity first, including dependency, conflicts and source locators. Then check delivery against the request, such as every in-scope frame or spreadsheet tab, completeness of changes and readback. A passing schema check does not establish historical accuracy.
- **Improve repeated work.** If the same issue recurs, update the existing reference or add a small targeted check. Keep one authoritative definition of each term or rule. Capture an unusual durable decision with its reason and evidence. Avoid repeating entire working notes or introducing a permanent process to answer one item.

Run the structural audit when using the bundled registers:

```sh
python3 scripts/audit_evidence.py --case-dir /path/to/private-case --json
```

Resolve broken IDs, missing references and unsupported status upgrades. Audit warnings invite review. The script checks structure and minimum evidence conditions; it cannot judge whether a document describes the right person.

## Present and hand off

Lead with what the check establishes and what remains uncertain. Give the relevant act, folio, frame, stable link or filename. For a detailed report, show the family chain with its sources and conflicts. Keep pending questions next to their next checks. Write natural prose for relatives and institutions.

Update the report in the requested format. [HTML template](../assets/report.template.html) and [Markdown template](../assets/final-report.template.md) are starting points. Fill the actual source links, remove sample placeholders and check rendering. For requested PDF output, export the verified HTML with `scripts/build_pdf.py` if a supported Chromium browser is available, then check page breaks and text.

Use compact handoff notes that point at existing files. Record last verified range, current candidates, exact blocker and next action. For a larger research plan, choose independently verifiable tasks, describe the evidence each would deliver and list real dependencies. A blocked request for a restricted source leaves other available routes open.
