# Import fidelity (prime directive)

Recipes are reference material people cook from. A wrong quantity, temperature,
time, or yield is a real-world failure. **Fidelity to the source outranks
everything else** — speed, style, tidiness, completeness.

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
