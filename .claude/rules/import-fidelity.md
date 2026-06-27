<!-- meta: title="Import fidelity (prime directive)" | type="rule-module" | archive="blimacake" -->
# Import fidelity (prime directive)

Recipes are reference material people cook from. A wrong quantity, temperature,
time, or yield is a real-world failure. **Fidelity to the source outranks
everything else** — speed, style, tidiness, completeness.

> **Phase note (2026-06-23):** the verbatim **import** is complete (see
> [ADR 0002](../../docs/adr/0002-curation-phase.md)). The verbatim baseline is
> preserved in the WXR export + git history + each recipe's `source_url`/`wp_guid`.
> The project is now in a **curation phase**: a defined set of post-import edits
> is sanctioned. Rules 1–5 below remain the discipline for any *new import*; the
> discipline that now governs *edits to imported recipes* is in
> [Curation discipline](#curation-discipline-post-import) at the end. The spirit
> is unchanged: **never silently corrupt a cook-from value.**

## Rules

1. **Import, don't transcribe from memory or from the rendered page.** Recipe
   content originates from the WXR export, converted by `tools/wxr_to_markdown.py`.
   Do not hand-type, paraphrase, "improve", modernise, or normalise recipe
   content. Do not regenerate a recipe's text from training knowledge.

2. **Quote-verify the risky fields.** Before a recipe is marked verified, the
   following must match the source **exactly**, checked by quoting the source:
   - every ingredient quantity and unit,
   - every temperature,
   - every time/duration,
   - the yield/servings.
   Record the check in the recipe's `verification` frontmatter.

3. **Flag, don't fix.** If the source looks wrong, ambiguous, or inconsistent
   (e.g. a step references an ingredient not listed), do **not** silently
   correct it. Preserve the source, describe the issue in `notes`, and raise it
   in the PR for the owner to decide.

4. **Preserve voice.** Headnotes and step phrasing stay in the author's words.

5. **Track reliability.** Every fidelity error — whether caught in review (a
   *catch*) or after merge (an *escape*) — is logged in
   `.working/hallucination-metrics.md` with its failure-mode class.

## Why

The site will disappear. Once it does, there is no longer an authoritative
source to check against — only this archive. Errors baked in now become
permanent. Verify while the source still exists.

## Curation discipline (post-import)

Once a recipe is imported and verified, these edits are sanctioned (ADR 0002).
They must be made by **re-runnable tools**, reviewed per category, and logged —
never hand-typed recipe-by-recipe.

1. **Dual-unit measurements.** Every measurement is shown in both metric and
   imperial via `tools/add_measurements.py`. Conversions are **dimension-
   preserving and exact**: volume → ml/L, weight → g/kg, °F → °C, inches → cm.
   No volume→weight density estimation. The converter is idempotent (safe to
   re-run; it never double-converts).

2. **Correct only clear defects.** Unambiguous typos, glued words, and units
   determinable from context may be corrected. Every change is logged in
   `.working/hallucination-metrics.md` (and the CHANGELOG). A value that cannot
   be determined from the recipe is **flagged, not invented** — Rule 3 (flag,
   don't fix) still applies to anything ambiguous.

3. **Tags are metadata, not content.** Tags come from the controlled vocabulary
   in `_meta/tags.yml` and are schema-validated; they never alter recipe text.

4. **Provenance is permanent.** Never remove or alter `source_url` / `wp_guid`.
   The pre-edit verbatim text remains in git history and the WXR.

5. **Log every content edit.** Measurement conversions, corrections, and
   re-categorizations are recorded (CHANGELOG + the relevant `.working/` log) so
   the curation trail stays auditable.

6. **Instruction readability pass (owner decision, 2026-06-27).** The owner has
   sanctioned a full **rephrase + re-segmentation of recipe instructions** for
   readability, grammar, and consistency across the archive. This deliberately
   **overrides Rule 4 (preserve voice) for the method/steps only**, and — because
   good rephrasing is per-recipe judgment — is an explicit, sanctioned exception to
   the "re-runnable tools, never hand-typed" rule above (it is editorial work, done
   per recipe, reviewed in **one PR per category**). The hard guardrail still holds:
   **never change a cook-from value.** Every quantity, unit, temperature, time,
   yield, pan/equipment size, and the inline metric/imperial conversions stay
   **verbatim**; only wording, grammar, flow, and step separation change, and no
   step's actions are added or dropped. Headnotes/tails are left as the author wrote
   them; this pass is scoped to the instructions.
