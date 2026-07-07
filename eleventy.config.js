// Eleventy config for the Blima Cake site.
// Input is site/; recipe content is read from recipes/ by site/_lib/load.js.
// The build is a generated VIEW over the Markdown; it never writes recipe content.

export default function (eleventyConfig) {
  // Site's own CSS and assets (site/assets -> /assets).
  eleventyConfig.addPassthroughCopy("site/assets");

  // Repo-root assets and the e-book, served from the site root.
  eleventyConfig.addPassthroughCopy({ "assets/branding": "assets/branding" });
  eleventyConfig.addPassthroughCopy({ "BlimaCake.epub": "BlimaCake.epub" });

  // Custom-domain marker for GitHub Pages (site/CNAME -> /CNAME).
  eleventyConfig.addPassthroughCopy("site/CNAME");

  // Recipe photos, kept at the same relative path the pages reference.
  for (const ext of ["jpg", "jpeg", "png", "webp", "avif", "gif"]) {
    eleventyConfig.addPassthroughCopy(`recipes/**/images/*.${ext}`);
  }

  eleventyConfig.addFilter("limit", (arr, n) => (arr || []).slice(0, n));
  eleventyConfig.addFilter("withImage", (arr) =>
    (arr || []).filter((r) => r.heroImage),
  );

  // schema.org/Recipe structured data for a recipe, as an escaped JSON string
  // safe to drop into a <script type="application/ld+json"> block.
  eleventyConfig.addFilter("recipeJsonLd", (recipe, siteUrl) => {
    const obj = {
      "@context": "https://schema.org",
      "@type": "Recipe",
      name: recipe.title,
      author: { "@type": "Person", name: "Blima Posluns" },
      url: siteUrl + recipe.url,
      recipeCategory: recipe.category,
      recipeIngredient: recipe.ingredients,
      recipeInstructions: (recipe.steps || []).map((text) => ({
        "@type": "HowToStep",
        text,
      })),
    };
    if (recipe.tags && recipe.tags.length) obj.keywords = recipe.tags.join(", ");
    if (recipe.yield) obj.recipeYield = recipe.yield;
    if (recipe.heroImage) obj.image = [siteUrl + recipe.heroImage];
    return JSON.stringify(obj).replace(/</g, "\\u003c");
  });

  return {
    dir: {
      input: "site",
      output: "_site",
      includes: "_includes",
      data: "_data",
    },
    markdownTemplateEngine: "njk",
    htmlTemplateEngine: "njk",
    templateFormats: ["njk", "md"],
  };
}
