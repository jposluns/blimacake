<!-- meta: title="Gate discipline" | type="rule-module" | archive="blimacake" -->
# Gate discipline

Gates (CI checks, validators, schema) exist to catch real problems. Never
weaken a gate to make a failure disappear.

## Rules

1. **Don't silence, fix.** A red check means investigate and fix the underlying
   problem — not delete the check, loosen the schema, add a blanket ignore, or
   skip the test.

2. **Schema is a contract.** Do not relax `_meta/recipe.schema.json` just to let
   a malformed recipe through. If the schema is genuinely wrong, change it
   deliberately in its own PR with justification.

3. **No "temporary" bypasses.** Disabling a gate "just to get this merged" is
   how archives rot. If a gate is blocking and the fix is large, stop and raise
   it.

4. **Gate changes are visible.** Any change to a validator, workflow, or schema
   is called out in the PR description and the CHANGELOG.

> Adapted from the `grc_library` Claude rules pack (`governance/gate-discipline.md`).
