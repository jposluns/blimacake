<!-- meta: title="ADR 0002 — Curation phase: sanctioned post-import edits" | type="adr" | archive="blimacake" -->
# ADR 0002 — Curation phase: sanctioned post-import edits

- **Status:** Accepted
- **Date:** 2026-06-23
- **Deciders:** Jeff Posluns (owner)
- **Supersedes (in part):** the verbatim-only posture of ADR 0001 §2, now that
  the import is complete.

## Context

Phase 1 is complete: all 16 categories (487 recipes) are imported from the WXR
export and were **quote-verified verbatim** at import time. The verbatim
discipline (every ingredient/step a verbatim substring of the WXR, enforced by
the import generators) existed to protect the *import* — to stop an LLM from
paraphrasing or corrupting a quantity while transcribing.

With the import finished, the owner has decided to improve the archive's
usefulness and browsability with edits that the verbatim-only posture forbade:
inline metric+imperial measurements, correction of clear source defects, a
controlled tag vocabulary, and re-categorization of a few borderline recipes.

## Decisions

1. **The verbatim import is done and is preserved.** The authoritative verbatim
   record lives in (a) the WXR export, (b) git history (the merged import
   commits #3–#20), and (c) each recipe's `source_url` + `wp_guid`. Curatorial
   edits from here do **not** destroy provenance — the original is always
   re-derivable.

2. **CI has no verbatim gate to weaken.** Fidelity at import time was enforced
   by the generators, not CI. The CI gates (schema validation, image check,
   markdownlint, link check, secret scan) remain in force and are **not**
   relaxed (gate-discipline still applies to them).

3. **Sanctioned post-import edits.** The following are now allowed, each
   deterministic and logged:
   - **Inline dual-unit measurements** — every measurement shown in both
     metric and imperial, by a deterministic, idempotent converter
     (`tools/add_measurements.py`). Conversions are **dimension-preserving and
     exact**: volume → ml/L, weight → g/kg, °F → °C, inches → cm. No
     volume→weight density estimation (that would add error to a cook-from
     field).
   - **Correction of clear source defects** — unambiguous typos, glued words,
     and missing units that are determinable from context. Every change is
     logged in `.working/hallucination-metrics.md`. Genuinely ambiguous values
     are still **flagged, not invented** (`.working/review-todo.md`).
   - **Controlled tags** — a governed vocabulary in `_meta/tags.yml`, populated
     into each recipe's `tags:` and schema-validated, for searchability.
   - **Re-categorization** — a small set of borderline recipes moved to a
     better-fitting category (folder move + `categories` + cross-links +
     source-map), proposed for owner sign-off.

4. **Discipline is retained, not abandoned.** Edits are made by re-runnable
   tools (not hand-typed per recipe), reviewed per category, logged, and shipped
   in focused PRs. The spirit of the prime directive — *don't silently corrupt a
   cook-from value* — still governs: corrections are justified and recorded;
   conversions are exact and mechanical.

## Consequences

- `import-fidelity.md` is reframed as curation discipline (below); `CLAUDE.md`
  notes the phase change.
- The archive is no longer byte-for-byte the WXR text; it is the WXR content
  **plus** exact unit conversions, logged corrections, and tags. Provenance is
  intact via the sources in Decision 1.
