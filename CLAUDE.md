<!-- meta: title="CLAUDE.md — Blima Cake Recipe Archive" | type="ai-operating-rules" | archive="blimacake" -->
# CLAUDE.md — Blima Cake Recipe Archive

Operating rules for Claude Code (and any AI assistant) in this repository.
Read this fully before acting. The rule modules in `.claude/rules/` are
authoritative; this file is the index and the project-specific context.

## What this project is

A **canonical archive** of the recipes from blimacake.com, stored as portable
Markdown + co-located images, governed for accuracy and destined to be made
public under CC BY 4.0 once the site retires. Accuracy and provenance outrank
speed, cleverness, and breadth.

## Why it is built this way

- The site will eventually go away; the archive must stand alone and migrate
  cleanly. Hence portable Markdown + schema.org-aligned frontmatter, not a
  WordPress dump.
- Recipes are reference material people will cook from. A wrong quantity is a
  real-world failure, so **fidelity to source is the prime directive**.

> **Phase note (2026-06-23):** the verbatim import is complete; the project is in
> a **curation phase** ([ADR 0002](docs/adr/0002-curation-phase.md)). Sanctioned
> post-import edits — inline metric+imperial conversions (exact), logged
> corrections of clear defects, controlled tags, re-categorization — are made by
> re-runnable tools and logged. The verbatim baseline is preserved in the WXR +
> git history. The prime directive's spirit holds: never silently corrupt a
> cook-from value.

## How to work here

- **Branch**: work on `claude/<topic>`; never commit to `main`.
- **One change, one PR, one CHANGELOG entry.** No skip path.
- **Import, don't transcribe**: recipe content comes from the WXR export via
  the deterministic tools in `tools/`. Do not hand-type or paraphrase recipe
  content from memory or from a rendered web page.
- **Quote-verify the risky fields**: ingredient quantities, temperatures,
  times, and yields must match the source exactly. Log catches/escapes in
  `.working/hallucination-metrics.md`.
- **Evidence before "done"**: enumerate, re-read, quote, and contradiction-check
  before claiming completion or that a file says something.
- **Clarify, don't guess**: surface material ambiguity to the owner.
- **Gates are sacred**: never weaken CI to turn a check green.
- **Scope**: recipes and their images only. Exclude the dogs' sections (Brie,
  Jackson, Chelsea) and the books/reading content.
- **Secrets**: never commit WordPress credentials, app passwords, or exports
  containing private data. `.gitignore` excludes `*.wxr` / `*.xml` exports and
  a `wp-export/` staging dir; keep raw exports out of the repo.

## Commands

```sh
# Validate recipe frontmatter against the JSON Schema
python tools/validate_frontmatter.py recipes/

# Check every referenced image exists and flag orphans
python tools/check_images.py recipes/

# Importer (Phase 1+): inspect a WordPress export before importing
python tools/wxr_to_markdown.py --input wp-export/blimacake.wxr --list-categories
```

## Active work

Phase 1 (recipe + image import) is in progress on branch
`claude/phase-1-import`. If asked to "continue" or "run the Phase 1 import",
read [`docs/phase-1-runbook.md`](docs/phase-1-runbook.md) first — it is the
session handoff with the locked decisions, prerequisites (re-upload the WXR
export; egress allowlist), and exact commands.

## Rule modules (`.claude/rules/`)

| Module | Purpose |
| --- | --- |
| `project-overview.md` | This project's specifics, scope, and conventions. |
| `import-fidelity.md` | Recipe transcription/verification discipline (project-specific). |
| `change-tracking.md` | Mandatory CHANGELOG entry per change. |
| `evidence-grounded-completion.md` | No completion/assertion without quoted evidence. |
| `clarify-before-acting.md` | Surface ambiguity before acting. |
| `gate-discipline.md` | Never weaken gates to silence failures. |
| `artefact-and-branch-discipline.md` | Branch and generated-artefact hygiene. |

## Upstream rule packs & skills

These rules are adapted for a content archive. The fuller, security-focused
corpus they draw on — plus its vetted third-party overlays (TikiTribe, Wiz,
Kariedo, addyosmani) — lives in the `grc_library` Claude rules pack and can be
layered in later via its `setup-generator-prompt.md`. See
[`.claude/rules/README.md`](.claude/rules/README.md) for the adoption notes and
which packs are relevant when the optional static-site phase begins.
