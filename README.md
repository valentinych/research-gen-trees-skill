# Genealogy Evidence Research

A portable Agent Skill for Codex and Claude Code. Research family branches, distinguish namesakes, trace each relationship to evidence, and verify changes to trees and spreadsheets. Works across regions, with archive routes for the former USSR and neighboring countries. Reports use the researcher's language and preserve original spellings.

## What is included

- A workflow for conflicting records, source independence, uncertain dates, unindexed scans and DNA leads.
- Practical guides for GEDCOM, church and household registers, cemetery photos, archive requests, interviews and multi-session research.
- [Žnivo MCP](skills/genealogy-evidence-research/references/zhnivo-mcp.md) setup with a runtime-provided key, and a [cemetery photo OCR workflow](skills/genealogy-evidence-research/references/cemetery-ocr.md) for inscriptions, multiple angles and spreadsheet verification.
- [Archival OCR and proofreading](skills/genealogy-evidence-research/references/archival-ocr.md) for metrical books, household registers and mixed forms. Covers Kavun and Agrest when available, independent readings, scan verification and follow-up searches.
- Case-register and report templates, plus local tools for auditing citations, checking GEDCOM, reviewing CSV imports and inspecting scan batches.
- Offline tests with fictional records.

## Install

Copy the whole [skill directory](skills/genealogy-evidence-research), including its references, scripts and templates. The instructions run in either client. Local checks use Python 3.10 or later. The optional scan montage needs Pillow and the optional PDF helper needs a Chromium browser. Web and archival access depend on your client and source permissions.

```sh
git clone https://github.com/valentinych/research-gen-trees-skill.git
cd research-gen-trees-skill

# Codex
mkdir -p ~/.agents/skills
cp -R skills/genealogy-evidence-research ~/.agents/skills/

# Claude Code
mkdir -p ~/.claude/skills
cp -R skills/genealogy-evidence-research ~/.claude/skills/
```

If you already have this skill, replace the previous folder with the new one as a unit. Project-local installation uses `.agents/skills/` for Codex and `.claude/skills/` for Claude Code. [Codex skill documentation](https://developers.openai.com/codex/skills), [Claude Code skill documentation](https://code.claude.com/docs/en/skills)

In Codex, invoke `$genealogy-evidence-research`. In Claude Code, invoke `/genealogy-evidence-research`.

> Compare these two GEDCOM exports. Show people and links added or changed. Cite the source of each proposed correction and list ambiguous matches for review.

## По-русски

Навык помогает проверять родство, читать метрические и похозяйственные книги, сверять фото памятников с таблицей и разбирать изменения GEDCOM. Он показывает источник каждого существенного утверждения, запоминает просмотренные диапазоны и продолжает поиск с последней проверенной точки.

> Сопоставь выписки из ПХК и фото памятников с моим деревом. Покажи, что подтверждено и где остались однофамильцы или конфликт дат. Приведи ссылки на записи.

## Проверка

```sh
python3 -m unittest discover -s tests -v
```

Примеры в тестах вымышлены. Материалы семейного дела следует хранить в отдельной частной папке.

## Credits and license

The skill integrates and adapts these approaches:

| Source | Contribution |
| --- | --- |
| [Denis Shiryaev · ex-ussr-kinship-research v1.56.0](https://github.com/DenisSergeevitch/ex-ussr-kinship-research/tree/v1.56.0) | Evidence protocol, archival practice, templates and portable utilities. |
| [Julius Brussee · Caveman](https://github.com/JuliusBrussee/caveman) | Concise updates that preserve technical details and expand when clarity requires it. |
| [forrestchang · Karpathy Guidelines](https://github.com/forrestchang/andrej-karpathy-skills) | Explicit assumptions, simple workflows, narrow edits and verifiable outcomes. |
| [Matt Pocock · Skills](https://github.com/mattpocock/skills) | Primary-source research, domain vocabulary, end-to-end verification, repeatable diagnosis, handoff and questionnaires. |
| [Žnivo · Indexing metrical books with AI](https://zhnivo.com/be/guides/jak-indeksavac-metryki-z-dapamohaj-shi/) | Model selection, independent readings and checking names, places and dates on the original scan. |

Code and instructions are distributed under [MIT](LICENSE). The copied materials from Denis Shiryaev retain their upstream notice. They include the case and report files under `assets/` and the scripts under `scripts/` other than the cemetery CSV checker.
