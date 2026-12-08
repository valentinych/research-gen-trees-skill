# GEDCOM and exports

Use the [FamilySearch GEDCOM specifications](https://gedcom.io/specs/) for the target version. Choose the stated importer and version first. With no stated preference, GEDCOM 5.5.1 UTF-8 is a reasonable compatibility default. A header change alone does not convert 5.5.1 to 7.

## Compare two exports

For a continuing case, use the [saved-tree workflow](search-and-continuation.md#продолжение-по-сохранённому-дереву) to determine whether a comparison is needed. When the request concerns a branch, extract that branch and the people needed to resolve its connections. A full export comparison is appropriate when the requested results cover the whole tree.

1. Preserve both originals and identify their export versions by reading their headers. Treat each file as a separate graph. Resolve its cross-references within that file.
2. Match records between files by a unique durable identifier only when the exporter preserves it. Verify uniqueness and compare a sample of unchanged people. Otherwise match using a discriminating combination of names, dates, places and relatives. An xref such as `@I42@` can be reused or renumbered across exports. Hold ambiguous matches for review.
3. Compare events and relationships for matched people. Show added records, changed values, added or changed edges and ambiguous mappings. Record people missing from the new export as differences. Apply authorized removals only after confirming the change was intended.
4. Trace each proposed correction to the supporting record or the exact export record. A difference between two exports establishes what changed in the data. Its evidence for the historical event depends on what the export cites and what you have reviewed.

## Export and verify

- Preserve original spellings, calendar and qualifiers such as `ABT`, `BEF`, `AFT`, `BET … AND …`. Keep birth and baptism, residence and birthplace, death and burial distinct. Preserve older uncertain facts as uncertain when converting the user's existing tree.
- Use `FAM` for family events. Encode each supported parent relationship so the receiving application will not infer an unsupported second parent. Keep unlinked family branches separate where useful. Where the requested export is a new evidence-based tree, unresolved candidate links stay in the working notes with locators.
- Preserve or add `SOUR` references and an event-level locator such as `PAGE`, along with an explanatory `NOTE` where needed. `QUAY` does not replace research status. Document custom tags or media links a target importer cannot represent. Keep the original file.
- Run `python3 scripts/check_gedcom.py TREE.ged --json` from the skill folder. For a register-backed export with `REFN` person IDs, add `--case-dir CASE_DIRECTORY`. The tool checks structure and references. Check the genealogy and citations in sample families against the evidence yourself.
- After an authorized application or spreadsheet update, reread the target and verify added people, changed facts and links. Before sharing a tree or report, minimize details about living people and review visibility.
