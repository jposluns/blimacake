<!-- meta: title="ADR 0001: Archive architecture" | type="adr" | archive="blimacake" -->
# ADR 0001: Archive architecture

- **Status:** Accepted
- **Date:** 2026-06-22
- **Deciders:** Jeff Posluns (owner)

## Context

The recipes on blimacake.com (Blima Posluns' personal blog, on WordPress) need
to be preserved as a durable, eventually-public document library on GitHub. The
site may be retired and its domain redirected to the archive later. Priorities,
in order: fidelity to source, strong guard rails and formal governance, and
portability beyond WordPress. The owner also maintains `grc_library`, whose
Claude Code rules pack and vetted third-party overlays can be reused.

## Decisions

1. **Portable Markdown, not a WordPress dump.** Each recipe is a page bundle
   (`recipes/<category>/<slug>/index.md` plus a co-located `images/` folder)
   with YAML frontmatter aligned to schema.org/Recipe and validated by a JSON
   Schema. This survives the site and migrates to any static generator.

2. **Import deterministically; never transcribe.** Content comes from a native
   WXR export via `tools/wxr_to_markdown.py`. Risky fields (quantities, times,
   temperatures, yields) are quote-verified against source. Rationale: an LLM
   paraphrasing a recipe can corrupt a quantity, which is a real cook-from
   failure, and after the site retires there is no source left to check.

3. **Native WXR export over REST/scraping.** The WP REST API is blocked by a
   WAF (observed HTTP 403), and scraping the rendered site is lossy and
   fragile. The owner has wp-admin and will export WXR + media.

4. **CC BY 4.0, attribute to Blima Posluns.** Matches the intent to share
   freely while crediting the author. (Public-domain/CC0 was considered;
   attribution was preferred.)

5. **Private until the site retires.** The repo stays private; a documented
   publication gate (see `GOVERNANCE.md`) controls the flip to public and the
   application of the full licence text.

   > **Superseded (2026-07-07):** the owner authorised publication and the
   > repository was made public (ahead of the WordPress site retiring), satisfying
   > the publication gate in `GOVERNANCE.md`. The collection is also served as a
   > website at <https://new.blimacake.com> ([ADR 0003](0003-static-site-phase.md)).
   > The rest of this decision (the licence and the gate itself) still stands.

6. **Governance & guard rails up front.** Branch protection + CODEOWNERS,
   PR template with a verification checklist, mandatory CHANGELOG entries, CI
   gates (schema, images, markdown lint, link check, secret scan), AI
   hallucination tracking in `.working/`, and a `.claude/` rules pack adapted
   from `grc_library`.

7. **Reuse `grc_library` selectively.** Carry the governance rules now; defer
   the secure-coding modules and most third-party overlays (TikiTribe, Wiz,
   Kariedo) until/unless an optional dynamic site introduces real code. The
   addyosmani skills (MIT) are earmarked for the site phase.

## Consequences

- Recipe authoring is a two-step flow (import stub → verify) rather than a
  one-shot conversion; slower but accurate.
- Contributors must run validators and update the CHANGELOG; CI enforces this.
- A future static site can be added without restructuring content, because
  presentation is deliberately separated from the archive.
