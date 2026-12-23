import { defineConfig } from "astro/config";
import { buildEnv } from "./src/lib/env.ts";

buildEnv(); // INDICHARTS_ENV must be staging or production: any other value, or none, stops the build here.

export default defineConfig({
  site: "https://indicharts.com",
  output: "static",
  build: { format: "directory", inlineStylesheets: "never" },
  srcDir: "./src",
  publicDir: "./public",
  outDir: process.env.INDICHARTS_OUT ?? "./dist",
});
