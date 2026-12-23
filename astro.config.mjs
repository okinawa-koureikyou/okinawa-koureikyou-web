import { defineConfig } from "astro/config";
const base = process.env.SITE_BASE || "/";
const prefix = base === "/" ? "" : "/" + base.split("/").filter(Boolean).join("/");
function prefixMarkdownLinks() {
  return (tree) => {
    const visit = (node) => {
      if (prefix && node.type === "raw" && typeof node.value === "string") {
        node.value = node.value.replace(/\b(href|src)=(["'])(\/(?!\/)[^"']*)\2/g, (all, key, quote, value) =>
          value.startsWith(prefix + "/") ? all : key + "=" + quote + prefix + value + quote);
      }
      if (prefix && node.properties) {
        for (const key of ["href", "src"]) {
          const value = node.properties[key];
          if (typeof value === "string" && value.startsWith("/") && !value.startsWith("//") && !value.startsWith(prefix + "/")) {
            node.properties[key] = prefix + value;
          }
        }
      }
      for (const child of node.children || []) visit(child);
    };
    visit(tree);
  };
}
export default defineConfig({
  site: process.env.SITE_ORIGIN || "https://www.okinawa-koureikyou.com",
  base: prefix || "/",
  trailingSlash: "always",
  markdown: { rehypePlugins: [prefixMarkdownLinks] },
});
