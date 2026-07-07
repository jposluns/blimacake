<!-- meta: title="`.claude/rules/`: rule modules" | type="rules-index" | archive="blimacake" -->
# `.claude/rules/`: rule modules

These modules govern AI-assisted work in this repository. `CLAUDE.md` (repo
root) is the index; these files are authoritative.

## Modules in this pack

| Module | Origin |
| --- | --- |
| `project-overview.md` | Project-specific. |
| `import-fidelity.md` | Project-specific (the prime directive for this archive). |
| `change-tracking.md` | Adapted from the `grc_library` rules pack. |
| `evidence-grounded-completion.md` | Adapted from the `grc_library` rules pack. |
| `clarify-before-acting.md` | Adapted from the `grc_library` rules pack. |
| `gate-discipline.md` | Adapted from the `grc_library` rules pack. |
| `artefact-and-branch-discipline.md` | Adapted from the `grc_library` rules pack. |

The modules above are **adaptations** tuned for a content archive, not verbatim
copies. They intentionally carry the *governance* half of the upstream pack and
omit the secure-coding modules (`core/`, `ai/`, `pipeline/`, `languages/`),
which target application code this archive does not contain.

## Layering the full upstream pack (optional, later)

The canonical, fuller pack lives in the **`grc_library`** repo under
`dev-security/claude-rules/` (pack v1.45.x, CC BY-SA 4.0). To layer it in
properly, with provenance headers and SHA pinning, run that pack's
`setup-generator-prompt.md` in a Claude Code session opened at this repo root.
It analyses the project, proposes which modules apply, and only writes files
after explicit approval.

### Vetted third-party overlays (from the pack's vetting log)

| Source | Licence | Relevance to this archive |
| --- | --- | --- |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | MIT | **Useful for the site code** (the static site is built and live): `frontend-ui-engineering`, `code-review-and-quality`, `documentation-and-adrs`, `git-workflow-and-versioning`, accessibility guidance. |
| [TikiTribe/claude-secure-coding-rules](https://github.com/TikiTribe/claude-secure-coding-rules) | MIT | Low now (no app code). Revisit only if a dynamic site is added. |
| [kariedo/claude-code-security-rules](https://github.com/kariedo/claude-code-security-rules) | MIT | Low now. Revisit with dynamic code. |
| [wiz-sec-public/secure-rules-files](https://github.com/wiz-sec-public/secure-rules-files) | CC-BY-NC-ND-4.0 | Low now. **NonCommercial/NoDerivatives**: note the licence constraint before adopting. |

> Trust gate: never auto-fetch external rules. Confirm the canonical URL, then
> stamp each imported file with a `Source:`/`Fetched:`/`SHA-256:` provenance
> header so upstream drift is detectable.

## Built-in Claude Code skills worth using here

- `artifact-design`: for the static site (built and live at new.blimacake.com).
- `code-review` / `security-review`: before merging tooling or site code.
- `verify`: to confirm the importer and site actually behave as intended.
