<!-- meta: title="pull request template" | type="github-template" | archive="blimacake" -->
## Summary

<!-- What does this PR change, and why? -->

## Type

- [ ] Recipe import / addition
- [ ] Recipe correction
- [ ] Tooling / CI
- [ ] Governance / docs
- [ ] Other:

## Verification checklist

- [ ] `CHANGELOG.md` updated (no skip path).
- [ ] Branch is `claude/*` or another feature branch — **not** `main`.
- [ ] No secrets or raw WordPress exports committed.

### For recipe changes

- [ ] Frontmatter validates: `python tools/validate_frontmatter.py recipes/`
- [ ] Images resolve, no orphans: `python tools/check_images.py recipes/`
- [ ] Provenance present (`source_url`, `wp_guid`) and added to `_meta/source-map.csv`.
- [ ] **Risky fields quote-verified against source** (quantities, temps, times, yield);
      `verification` frontmatter updated.
- [ ] Any source ambiguity/discrepancy is **flagged in `notes`**, not silently corrected.
- [ ] Only recipes — no dogs (Brie/Jackson/Chelsea) or books content.
- [ ] Fidelity catches/escapes logged in `.working/hallucination-metrics.md`.

## Notes / open questions

<!-- Anything the reviewer should decide or be aware of. -->
