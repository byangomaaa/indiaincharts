import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://indicharts.com",
  output: "static",
  build: { format: "directory", inlineStylesheets: "never" },
  srcDir: "./src",
  publicDir: "./public",
  outDir: "./dist",
});
