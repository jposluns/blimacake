<!-- meta: title="Deploying the site" | type="doc" | archive="blimacake" -->
# Deploying the site to GitHub Pages

The website is built from the Markdown by [`.github/workflows/pages.yml`](../.github/workflows/pages.yml)
and published to GitHub Pages at `new.blimacake.com`. This note lists the one-time
setup the owner does, and how deploys happen after that.

> **Status: complete and live.** The setup below has been done and the site is live at
> <https://new.blimacake.com>. These steps are kept for reference (for example, to
> reconfigure the domain or to redo setup on a new host).

## One-time setup

1. **Make the repository public.** GitHub Pages needs a public repository on the free
   plan. (Pages on a private repository requires a paid plan.)
2. **Turn on Pages with the Actions source.** In the repository, go to
   **Settings > Pages > Build and deployment** and set **Source** to
   **GitHub Actions**. Until this is done, the workflow's deploy step will fail; that
   is expected.
3. **Point the DNS at GitHub.** At the DNS provider for `blimacake.com`, add one
   record for the subdomain:

   | Field | Value |
   | --- | --- |
   | Type | `CNAME` |
   | Host / Name | `new` (this makes `new.blimacake.com`) |
   | Value / Target | `jposluns.github.io.` |
   | TTL | provider default |

   The target is the GitHub Pages host for this account (`jposluns.github.io`), not the
   repository. Some providers want the trailing dot on the target; others add it for
   you.
4. **Set the custom domain in GitHub.** In **Settings > Pages > Custom domain**, enter
   `new.blimacake.com` and save. The repository already ships a `CNAME` file in the
   built site, so this field may already be filled in. Once the DNS has propagated,
   tick **Enforce HTTPS** (the certificate can take up to about an hour to issue).

## How deploys happen after setup

- **Automatically** on every push to `main` that touches the site or the recipes
  (`site/**`, `recipes/**`, the Eleventy config, `package*.json`, or the e-book).
- **Manually** at any time from the **Actions** tab: open the **pages** workflow and
  choose **Run workflow**.

Each run rebuilds the whole site and the Pagefind search index from the current
Markdown, so the published site always matches the archive.

## Later: moving the apex domain

When the WordPress site at `blimacake.com` retires and you want the bare
`blimacake.com` (not just the `new.` subdomain) to serve this archive, the apex
needs `A` (and `AAAA`) records pointing at GitHub's Pages addresses rather than a
`CNAME`. GitHub publishes the current Pages IP addresses in its documentation; confirm
them there at the time, since hosting addresses can change, and then set the custom
domain to `blimacake.com`. This is a separate step for later, not part of the initial
`new.blimacake.com` launch.
