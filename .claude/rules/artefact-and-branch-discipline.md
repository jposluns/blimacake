<!-- meta: title="Artefact & branch discipline" | type="rule-module" | archive="blimacake" -->
# Artefact & branch discipline

## Branches

- Never commit to `main`. Work on `claude/<topic>` (or another feature branch).
- One coherent change per branch / PR.
- Push to the designated branch only; do not push elsewhere without explicit
  permission.

## Generated artefacts & secrets

- **Never commit raw WordPress exports.** `*.wxr`, `*.xml`-style exports, and the
  `wp-export/` staging dir are git-ignored and must stay local — they can
  contain drafts, comments, and PII.
- **Never commit credentials** — WordPress passwords, application passwords,
  API tokens, `.env` files. If a secret is exposed, treat it as compromised:
  rotate it and report.
- Keep build output (`node_modules/`, `dist/`, caches) out of the repo.
- Co-locate recipe images under each recipe's `images/`; don't scatter binaries
  elsewhere.

## Hygiene

- Don't leave stray scratch files in the repo; use a local scratch area.
- `.working/` is the sanctioned home for process/audit artefacts and is tracked
  on purpose.

> Adapted from the `grc_library` Claude rules pack (`governance/artefact-and-branch-discipline.md`).
