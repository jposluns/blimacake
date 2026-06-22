# Governance

This archive favours strong guard rails and a formal, auditable process over
speed. Nothing reaches `main` without review and passing checks.

## Roles

| Role | Who | Responsibility |
| --- | --- | --- |
| Owner / Maintainer | @jposluns | Final approval on all changes; sole `CODEOWNER`; holds publication decision. |
| Contributor | Any approved collaborator or AI assistant working under these rules | Proposes changes via pull request. |

## Branching

- `main` is protected and always releasable.
- All work happens on feature branches (e.g. `claude/<topic>`), never directly
  on `main`.
- See [`.claude/rules/artefact-and-branch-discipline.md`](.claude/rules/artefact-and-branch-discipline.md).

## Change process (additions & modifications)

1. **Open a branch** describing the change.
2. **Make the change**, including:
   - a [`CHANGELOG.md`](CHANGELOG.md) entry (mandatory — no skip path);
   - for recipe changes, accurate `source_url` / `wp_guid` provenance and any
     fidelity notes;
   - updates to `_meta/source-map.csv` when recipes are added/moved.
3. **Open a pull request** using the template; complete the verification
   checklist honestly.
4. **CI gates must pass**: markdown lint, frontmatter schema validation, link
   check, image-integrity check.
5. **Owner review and approval** (`CODEOWNERS`).
6. **Merge** (squash preferred for a clean history).

## Gate discipline

CI gates exist to catch real problems. They are never weakened, disabled, or
narrowed merely to make a red check go green. If a gate is wrong, fix the gate
deliberately in its own change with justification recorded in the PR and
CHANGELOG. See [`.claude/rules/gate-discipline.md`](.claude/rules/gate-discipline.md).

## AI assistant participation

When Claude Code (or any AI assistant) contributes, it operates under
[`CLAUDE.md`](CLAUDE.md) and `.claude/rules/`. Key obligations:

- **Evidence-grounded completion** — no "done" claim without enumerated,
  re-read, quoted, contradiction-checked evidence.
- **Import fidelity** — recipe content is transcribed from source by
  deterministic tooling and quote-verified, never paraphrased from memory.
- **Hallucination tracking** — catches and escapes are recorded in
  [`.working/hallucination-metrics.md`](.working/hallucination-metrics.md).
- **Clarify before acting** — material ambiguity is surfaced, not guessed.

## Publication gate (Phase 4)

The repository is **private** until **all** of the following hold:

1. blimacake.com has ceased operation (or the owner explicitly authorises early
   publication).
2. `LICENSE` contains the full, verbatim CC BY 4.0 legal code (attribution to
   Blima Posluns is already set).
3. A full validation sweep passes with no outstanding fidelity discrepancies.

Only the Owner may flip visibility to public.
