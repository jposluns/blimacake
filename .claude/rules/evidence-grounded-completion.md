<!-- meta: title="Evidence-grounded completion" | type="rule-module" | archive="blimacake" -->
# Evidence-grounded completion

No completion claim, and no assertion about what a file or the repo state
contains, without evidence you have actually gathered.

## Rules

1. **Don't claim "done" on faith.** Before saying a task is complete, verify it:
   enumerate the affected files, re-read them, and confirm the change is present
   and correct. For recipes, "done" additionally requires the fidelity checks in
   `import-fidelity.md`.

2. **Don't assert file contents from memory.** If you state that a file says X,
   you must have read it in this session and be able to quote the relevant line.

3. **Contradiction-check.** Actively look for evidence that would *disprove* your
   claim (a missing image, a quantity that doesn't match, a step out of order),
   not just evidence that confirms it.

4. **Run the gates.** Where validators exist (`tools/validate_frontmatter.py`,
   `tools/check_images.py`), run them and report the actual output rather than
   predicting success.

5. **Report faithfully.** If something failed, was skipped, or is uncertain, say
   so plainly with the evidence. Do not round "mostly works" up to "done".

> Adapted from the `grc_library` Claude rules pack (`governance/evidence-grounded-completion.md`).
