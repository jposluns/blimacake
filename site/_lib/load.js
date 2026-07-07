// Shared recipe loader for the Eleventy site.
//
// The Markdown recipes under recipes/<category>/<slug>/index.md are the single
// source of truth (ADR 0001/0003). This module reads them, parses the
// frontmatter, and renders the body to HTML for display. It never alters a
// cook-from value; it only reads.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import matter from "gray-matter";
import MarkdownIt from "markdown-it";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(__dirname, "..", "..");
const RECIPES_DIR = path.join(REPO, "recipes");

const md = new MarkdownIt({ html: true, linkify: true, typographer: false });

// Turn "Sauces & Rubs" or a folder name into a URL-safe slug.
function slugify(value) {
  return String(value)
    .toLowerCase()
    .replace(/&/g, " and ")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/(^-|-$)/g, "");
}

// Prepare a recipe body for the site: drop the leading H1 (the page renders the
// title itself) and the breadcrumb line (its links point at repo README files,
// not site pages). HTML comment markers are left in place; they render to
// nothing. Cross-recipe links ending in index.md are rewritten to directory
// URLs so they resolve on the site.
function prepareBody(raw) {
  const lines = raw.split("\n");
  const out = [];
  let droppedH1 = false;
  for (const line of lines) {
    const trimmed = line.trim();
    if (!droppedH1 && trimmed.startsWith("# ")) {
      droppedH1 = true;
      continue;
    }
    if (trimmed.startsWith("<!-- nav -->")) continue;
    out.push(line);
  }
  let body = out.join("\n").trim();
  // "../../sauces-rubs/foo/index.md" -> "../../sauces-rubs/foo/" (site uses dirs)
  body = body.replace(/\(([^)]*?)\/index\.md\)/g, "($1/)");
  return md.render(body);
}

let cache = null;

export function loadRecipes() {
  if (cache) return cache;
  const recipes = [];
  const categoryFolders = fs
    .readdirSync(RECIPES_DIR, { withFileTypes: true })
    .filter((d) => d.isDirectory() && !d.name.startsWith("_"));

  for (const catDir of categoryFolders) {
    const catPath = path.join(RECIPES_DIR, catDir.name);
    const slugFolders = fs
      .readdirSync(catPath, { withFileTypes: true })
      .filter((d) => d.isDirectory());

    for (const slugDir of slugFolders) {
      const indexPath = path.join(catPath, slugDir.name, "index.md");
      if (!fs.existsSync(indexPath)) continue;
      const { data, content } = matter(fs.readFileSync(indexPath, "utf8"));

      const categoryLabel = (data.categories && data.categories[0]) || catDir.name;
      const relPath = `${catDir.name}/${slugDir.name}`;
      const images = Array.isArray(data.images) ? data.images : [];
      const hero = images.length ? images[0] : null;

      recipes.push({
        title: data.title || slugDir.name,
        slug: slugDir.name,
        relPath, // e.g. "cakes/best-banana-bread"
        url: `/recipes/${relPath}/`,
        category: categoryLabel,
        categoryFolder: catDir.name,
        categorySlug: slugify(categoryLabel),
        tags: Array.isArray(data.tags) ? data.tags : [],
        yield: data.yield || "",
        ingredients: Array.isArray(data.ingredients) ? data.ingredients : [],
        steps: Array.isArray(data.steps) ? data.steps : [],
        sourceUrl: data.source_url || "",
        date: data.original_date || "",
        heroImage: hero ? `/recipes/${relPath}/${hero.file}` : null,
        heroAlt: hero ? hero.alt || data.title || "" : "",
        bodyHtml: prepareBody(content),
      });
    }
  }

  recipes.sort((a, b) => a.title.localeCompare(b.title));
  cache = recipes;
  return recipes;
}

export function loadCategories() {
  const byCat = new Map();
  for (const r of loadRecipes()) {
    if (!byCat.has(r.categorySlug)) {
      byCat.set(r.categorySlug, {
        label: r.category,
        slug: r.categorySlug,
        url: `/category/${r.categorySlug}/`,
        recipes: [],
      });
    }
    byCat.get(r.categorySlug).recipes.push(r);
  }
  const cats = [...byCat.values()];
  cats.sort((a, b) => a.label.localeCompare(b.label));
  return cats;
}

export function loadTags() {
  const byTag = new Map();
  for (const r of loadRecipes()) {
    for (const t of r.tags) {
      if (!byTag.has(t)) byTag.set(t, { name: t, recipes: [] });
      byTag.get(t).recipes.push(r);
    }
  }
  const tags = [...byTag.values()];
  tags.sort((a, b) => a.name.localeCompare(b.name));
  return tags;
}
