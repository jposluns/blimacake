// Eleventy config for the Blima Cake site.
// Input is site/; recipe content is read from recipes/ by site/_lib/load.js.
// The build is a generated VIEW over the Markdown; it never writes recipe content.

export default function (eleventyConfig) {
  // Site's own CSS and assets (site/assets -> /assets).
  eleventyConfig.addPassthroughCopy("site/assets");

  // Repo-root assets and the e-book, served from the site root.
  eleventyConfig.addPassthroughCopy({ "assets/branding": "assets/branding" });
  eleventyConfig.addPassthroughCopy({ "BlimaCake.epub": "BlimaCake.epub" });

  // Recipe photos, kept at the same relative path the pages reference.
  for (const ext of ["jpg", "jpeg", "png", "webp", "avif", "gif"]) {
    eleventyConfig.addPassthroughCopy(`recipes/**/images/*.${ext}`);
  }

  eleventyConfig.addFilter("limit", (arr, n) => (arr || []).slice(0, n));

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
