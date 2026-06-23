<!-- meta: title="Change tracking" | type="rule-module" | archive="blimacake" -->
# Change tracking

Every change carries a record. There is no skip path.

## Rules

1. **One change, one PR, one CHANGELOG entry.** Each pull request adds an entry
   to `CHANGELOG.md` under `[Unreleased]`, in the appropriate section
   (`Added` / `Changed` / `Fixed` / `Removed`). A terse entry is acceptable for
   ancillary changes; the absence of an entry is not.

2. **Recipe changes are double-logged.** Recipe additions/edits also update
   `_meta/source-map.csv` (provenance) and, for imports, `.working/import-log.md`
   (per-recipe detail).

3. **Don't rewrite history to avoid an entry.** The CHANGELOG is the
   human-readable audit trail; keep it honest and current.

## Format

Follow [Keep a Changelog](https://keepachangelog.com/). Releases are cut by
moving `[Unreleased]` items under a dated version heading when appropriate.

> Adapted from the `grc_library` Claude rules pack (`governance/change-tracking.md`).
